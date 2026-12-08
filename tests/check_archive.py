"""Check the real authored archive before release, not just synthetic fixtures."""
import json,sys,re,hashlib
from pathlib import Path
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread

root=Path(sys.argv[1]).resolve()
ids={
"einsteins-make-terrible-edisons":("2024-02-09","55853b78f8a28bc66986560161c046434aa7b325"),
"science-in-the-crossfire":("2024-12-01","0119e3881b66e0cbdb17cf3b3ecf6f296532f512"),
"science-without-scientists":("2025-09-18","bde4e887f8888b2c04717617e21df12cd58d75a8"),
"ai-will-never-save-science-from-fraud":("2025-10-09","07f0a37f8773a30be269b6294d361a83009e7780"),
"why-ai-is-making-us-worse-at-thinking":("2026-02-26","95faa12b286b0b8e26b605c48f79b25d8341990c"),
"the-ai-mistake-i-see-smart-people-making":("2026-06-21","0d698ef724c456a1880c3d3e6d58abbbaaf9dcb1")}
graph=json.loads((root/"knowledge-graph.jsonld").read_text())
nodes={n["@id"]:n for n in graph["@graph"]}
for slug,(day,blob) in ids.items():
    folder=root/"articles"/slug
    rec=json.loads((folder/"record.json").read_text())
    assert rec["date"]==day and rec["origin"]["published_at"][:10]==day
    work=nodes[rec["entity_id"]]
    assert work["@type"]=="BlogPosting" and work["isBasedOn"]==rec["origin"]["url"]
    assert work["author"]=={"@id":"https://khalid-saqr.github.io/#khalid-saqr"}
    data=(folder/"article.md").read_bytes()
    if rec["revision"]==1:
        assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==blob,slug
    html=(folder/"index.html").read_text()
    assert rec["origin"]["url"] in html and "FROM THE ARCHIVE" in html
    assert "citation_pdf_url" not in html and not (folder/"article.pdf").exists()
    assert 'content="index, follow, max-image-preview:large"' in html
assert "https://www.amazon.com/dp/B0GCVNS4QR" in nodes and "https://www.amazon.com/dp/B0H3DWP3SP" in nodes
assert "https://knowdyn.github.io/VascuQuest/#page-scientific-integrity" in nodes
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
count=0
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in [(1440,1000),(390,844),(320,720)]:
            for scheme in ("light","dark"):
                page=browser.new_page(viewport={"width":width,"height":height},color_scheme=scheme,java_script_enabled=False)
                page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                for slug in ids:
                    response=page.goto(base+"articles/"+slug+"/")
                    assert response and response.ok
                    assert page.locator("h1").count()==1
                    assert page.locator("#origin-heading").is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(slug,width,scheme)
                    assert page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
                    count+=1
                page.close()
        browser.close()
finally:server.shutdown();server.server_close()
print(f"PASS: {len(ids)} authentic archived essays, original dates and exact revision-1 Git bytes, source provenance, book and research entities; {count} HTTP browser combinations.")
