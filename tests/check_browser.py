"""Test actual rendered preview pages without JavaScript or external network."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
import threading
import os
import sys
import base64
import re
import mimetypes
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

root=Path(sys.argv[1]).resolve()
shots=Path(sys.argv[2]).resolve(); shots.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
paths=['','articles/essay-test/','articles/mathematics-test/','articles/working-paper-test/','topics/','scholarly/']
count=0
inline="--inline" in sys.argv

def offline_html(path):
    # Same generated HTML, CSS and image bytes, inlined for a local visual check.
    html=path.read_text()
    def css(m): return '<style>'+ (path.parent/unquote(m[1])).read_text()+'</style>'
    def img(m):
        asset=(path.parent/unquote(m[1])).resolve()
        mime=mimetypes.guess_type(asset)[0] or 'application/octet-stream'
        return 'src="data:'+mime+';base64,'+base64.b64encode(asset.read_bytes()).decode()+'"'
    html=re.sub(r'<link rel="stylesheet" href="([^"]+)">',css,html)
    return re.sub(r'src="([^"]+)"',img,html)
try:
    with sync_playwright() as p:
        kwargs={'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}
        browser=p.chromium.launch(**kwargs)
        for width,height in [(1440,1000),(390,844),(320,720)]:
            for scheme in ['light','dark']:
                page=browser.new_page(viewport={'width':width,'height':height},color_scheme=scheme,java_script_enabled=False,reduced_motion='reduce')
                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                for url in paths:
                    if inline:
                        page.set_content(offline_html(root/url/'index.html'),wait_until='load')
                    else:
                        response=page.goto(base+url); assert response and response.ok,url
                    assert page.locator('h1').count()==1,url
                    assert page.locator('meta[name=robots]').get_attribute('content')=='noindex, nofollow'
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(width,scheme,url)
                    assert page.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)'),url
                    assert page.locator('main').is_visible(),url
                    if 'mathematics' in url: assert page.locator('math').count()>=3
                    if 'working-paper' in url:
                        assert page.locator('#abstract-heading').is_visible()
                        assert page.get_by_role('link',name='Full text PDF').count()==1
                        assert page.locator('#reference-heading').is_visible()
                    if url=='scholarly/': assert page.get_by_role('link',name='Full text PDF').count()==1
                    if url=='topics/': assert page.get_by_role('heading',name='Mathematics',exact=True).count()==1
                    if not url:
                        page.keyboard.press('Tab'); assert page.locator('.skip').evaluate('(e)=>e===document.activeElement'); page.locator('.skip').evaluate('(e)=>e.blur()')
                    if width in (1440,390) and scheme=='light':
                        page.screenshot(path=str(shots/(f'{url.strip("/").replace("/","-") if url else "home"}-{width}.png')),full_page=True)
                    if width==1440 and scheme=='dark' and 'mathematics' in url: page.screenshot(path=str(shots/'mathematics-dark.png'),full_page=True)
                    count+=1
                page.close()
        browser.close()
finally: server.shutdown(); server.server_close()
print(f'PASS ({"in-memory visual" if inline else "HTTP"}): {count} page/viewport/appearance combinations, JavaScript disabled; no page overflow, missing images or heading violations')
