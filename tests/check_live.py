"""Compare deployed public files byte-for-byte with the qualified Pages artifact."""
import json,sys,time,hashlib
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
from urllib.parse import quote
root=Path(sys.argv[1]).resolve()
base="https://khalid-saqr.github.io/cerebro/"
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"Cerebro release verification","Cache-Control":"no-cache"}),timeout=30) as r:
        assert r.status==200 and r.url.startswith(base) or url.endswith("/robots.txt") and r.status==200
        assert "noindex" not in r.headers.get("X-Robots-Tag","").lower(),url
        return r.read()
for attempt in range(8):
    try:
        assert get(base+"knowledge-graph.jsonld")== (root/"knowledge-graph.jsonld").read_bytes()
        break
    except Exception:
        if attempt==7:raise
        time.sleep(15)
count=0
for path in sorted(root.rglob("*")):
    if not path.is_file() or path.name==".nojekyll":continue
    rel=path.relative_to(root).as_posix()
    u=base+quote(rel.removesuffix("index.html") if rel.endswith("index.html") else rel,safe="/")
    assert get(u)==path.read_bytes(),"Deployed byte mismatch: "+u
    count+=1
rp=RobotFileParser()
try:
    rp.parse(get("https://khalid-saqr.github.io/robots.txt").decode().splitlines())
except HTTPError as e:
    if e.code not in (404,410):raise
    rp.parse(["User-agent: *","Allow: /"])
catalog=json.loads((root/"publications.json").read_text())["articles"]
for a in catalog:
    for agent in ("Googlebot","bingbot","*"):
        assert rp.can_fetch(agent,a["url"]),(agent,a["url"])
    assert rp.can_fetch("Googlebot",a["url"]+"article.jsonld")
    if a["pdf"]:assert rp.can_fetch("Googlebot",a["pdf"])
print(f"PASS: {len(catalog)} live article packages; {count} deployed files match exact qualified bytes; host robots allows crawling (basic RobotFileParser check).")
