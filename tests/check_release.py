"""Release qualification with HTTP browser, axe and explicit asset budgets."""
import json,sys,time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

dist,preview,evidence=map(lambda x:Path(x).resolve(),sys.argv[1:4])
evidence.mkdir(parents=True,exist_ok=True)
axe=Path("node_modules/axe-core/axe.min.js").resolve()
results=[]; failures=[]; incomplete=[]
for root in (dist,preview):
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root)))
    Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width,height in [(1440,1000),(390,844),(320,720)]:
                for scheme in ("light","dark"):
                    page=browser.new_page(viewport={"width":width,"height":height},color_scheme=scheme,reduced_motion="reduce")
                    page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                    for path in sorted(root.rglob("index.html")):
                        rel=path.parent.relative_to(root).as_posix().strip(".")
                        url=base+(rel+"/" if rel else "")
                        response=page.goto(url,wait_until="load")
                        assert response and response.ok,url
                        assert page.locator("h1").count()==1,url
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(url,width,scheme)
                        page.evaluate("Promise.all(Array.from(document.images).map(i=>{i.loading='eager';return i.decode()}))")
                        assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
                        page.add_script_tag(path=str(axe))
                        audit=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})")
                        for v in audit["violations"]:
                            failures.append({"site":root.name,"page":rel,"width":width,"scheme":scheme,"id":v["id"],"nodes":[{"target":n["target"],"summary":n.get("failureSummary")} for n in v["nodes"]]})
                        for v in audit["incomplete"]:
                            incomplete.append({"site":root.name,"page":rel,"width":width,"scheme":scheme,"id":v["id"]})
                        perf=page.evaluate("""()=>({transfer:performance.getEntriesByType('resource').reduce((n,e)=>n+e.decodedBodySize,0),dcl:performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,load:performance.getEntriesByType('navigation')[0].loadEventEnd})""")
                        # Local resource-size budget, not a field Core Web Vitals claim.
                        assert path.stat().st_size<=200000,(path,"HTML budget")
                        assert perf["transfer"]<=2_000_000,(path,perf)
                        results.append({"site":root.name,"page":rel,"width":width,"appearance":scheme,"html_bytes":path.stat().st_size,"local_resource_bytes":perf["transfer"],"local_dcl_ms":round(perf["dcl"],1),"local_load_ms":round(perf["load"],1)})
                        if root==dist and width in (1440,390) and scheme=="light":
                            page.screenshot(path=str(evidence/(rel.replace("/","-") or "home"))+"-"+str(width)+".png",full_page=True)
                    page.close()
            browser.close()
    finally:server.shutdown();server.server_close()
report={"checks":results,"violations":failures,"manual_review":incomplete,"scope":"Automated WCAG tag checks; local transfer budget, not field CWV or full conformance certification."}
(evidence/"release-audit.json").write_text(json.dumps(report,indent=2))
assert not failures,json.dumps(failures,ensure_ascii=False)[:16000]
base="https://khalid-saqr.github.io/cerebro/"
for p in dist.rglob("index.html"):
    s=p.read_text(); assert "example.invalid/cerebro/" not in s
    if p==dist/"scholarly/index.html" and 'content="noindex, follow"' in s: continue
    assert 'content="index, follow, max-image-preview:large"' in s
    rel=p.parent.relative_to(dist).as_posix().strip(".")
    assert 'rel="canonical" href="'+base+(rel+"/" if rel else "")+'"' in s
    assert base+(rel+"/" if rel else "") in {x.text for x in ET.parse(dist/"sitemap.xml").findall(".//{*}loc")}
print(f"PASS: {len(results)} release page/viewport/appearance checks, zero automated axe violations; crawler metadata and asset budgets passed; {len(incomplete)} manual-review flags recorded.")
