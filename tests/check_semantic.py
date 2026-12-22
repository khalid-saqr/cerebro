"""Qualify publication packages, metadata consistency and synthetic-content isolation."""
import json
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import re
import subprocess
import sys
from urllib.parse import urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.semantic import check_graph, PREVIEW_BASE

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(); self.meta={}; self.links={}; self.scripts=[]; self.buffer=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="meta" and ("name" in a or "property" in a): self.meta.setdefault(a.get("name",a.get("property")),[]).append(a.get("content"))
        if tag=="link" and "rel" in a: self.links.setdefault(a["rel"],[]).append(a.get("href"))
        if tag=="script" and a.get("type")=="application/ld+json": self.buffer=""
    def handle_data(self,data):
        if self.buffer is not None: self.buffer+=data
    def handle_endtag(self,tag):
        if tag=="script" and self.buffer is not None: self.scripts.append(json.loads(self.buffer)); self.buffer=None

def metadata(path):
    p=Metadata(); p.feed(path.read_text()); return p
def read(path): return json.loads(path.read_text())
def size_png(path):
    b=path.read_bytes(); assert b[:8]==b"\x89PNG\r\n\x1a\n"
    return int.from_bytes(b[16:20],"big"),int.from_bytes(b[20:24],"big")

def validate(preview,dist):
    manifest=read(preview/"manifest.json"); index=read(preview/"publications.json"); assert index["preview"] and len(index["articles"])==len(manifest)==3
    global_graph=read(preview/"knowledge-graph.jsonld"); check_graph(global_graph)
    nodes={n["@id"]:n for n in global_graph["@graph"]}
    assert all(k.startswith(PREVIEW_BASE) for k in nodes)
    for p in preview.rglob("index.html"):
        m=metadata(p); assert len(m.scripts)==1 and m.meta["robots"]==["noindex, nofollow"]
        assert "canonical" not in m.links
        check_graph(m.scripts[0])
        for n in m.scripts[0]["@graph"]:
            canonical=nodes[n["@id"]]
            assert all(v==canonical[k] for k,v in n.items()),(p,n["@id"])
    for slug,row in manifest.items():
        folder=preview/"articles"/slug; record=read(folder/"record.json"); m=metadata(folder/"index.html")
        assert record["id"]==row["id"] and record["fingerprint"]==row["fingerprint"]
        assert record["preview"] and record["author"]=="Editorial test fixture"
        graph=read(folder/"article.jsonld"); assert graph==m.scripts[0]
        work=nodes[record["entity_id"]]
        assert work["headline"]==record["title"] and work["identifier"]==record["id"]
        assert m.meta["og:title"]==[record["title"]]
        assert m.meta["og:image"]==[record["url"]+"images/social.png"]
        assert len(set(work["image"]))==3
        for name,w,h in [("social.png",1200,630),("wide.png",1200,675),("standard.png",1200,900),("square.png",1200,1200)]:
            assert size_png(folder/"images"/name)==(w,h)
        assert (folder/"article.md").read_bytes()==(Path(__file__).resolve().parent/"fixtures"/slug/"article.md").read_bytes()
        assert row["id"] in (folder/"citation.bib").read_text() and record["title"] in (folder/"citation.ris").read_text()
        if slug=="working-paper-test":
            assert work["@type"]=="ScholarlyArticle" and work["citation"] and record["pdf"]==record["url"]+"article.pdf"
            assert m.meta["citation_title"]==[record["title"]] and m.meta["citation_author"]==["Editorial test fixture"]
            assert m.meta["citation_pdf_url"]==[record["pdf"]]
            pdf=folder/"article.pdf"; assert 1000 < pdf.stat().st_size <= 5_000_000
            txt=subprocess.check_output(["pdftotext",str(pdf),"-"],text=True); normalized=" ".join(txt.split())
            for required in [record["title"],"Editorial test fixture","Abstract","Results","References","QUALIFICATION FIXTURE"]:
                assert required in normalized,(required,normalized[:500])
            assert "References supplied by the author" not in normalized
            assert "0000-0002-3058-2705" not in txt
            info=subprocess.check_output(["pdfinfo",str(pdf)],text=True)
            assert re.search(r"Tagged:\s+yes",info),info
            assert "https://example.invalid/cerebro/" in txt
            assert 'href="../mathematics-test/"' in (folder/"index.html").read_text()
        else:
            assert work["@type"]=="BlogPosting"
            assert not any(k.startswith("citation_") for k in m.meta)
            assert not (folder/"article.pdf").exists()
    sm=ET.parse(preview/"sitemap.xml")
    urls={x.text for x in sm.findall(".//{*}loc")}
    assert urls=={PREVIEW_BASE,PREVIEW_BASE+"topics/",PREVIEW_BASE+"scholarly/",PREVIEW_BASE+"connections/",*(r["url"] for r in index["articles"])}
    rss=ET.parse(preview/"feed.xml"); assert {x.text for x in rss.findall(".//item/link")}=={r["url"] for r in index["articles"]}
    assert size_png(preview/"assets/social.png")== (1200,630)
    # Production uses the real canonical author, but test fixtures never appear.
    prod=read(dist/"publications.json"); assert not prod["preview"]
    g=read(dist/"knowledge-graph.jsonld"); check_graph(g)
    assert any(n["@id"]=="https://khalid-saqr.github.io/#khalid-saqr" and n["@type"]=="Person" for n in g["@graph"])
    assert not any("example.invalid" in n["@id"] for n in g["@graph"])
    assert all(not r["url"].endswith(("/essay-test/","/mathematics-test/","/working-paper-test/")) for r in prod["articles"])
    base="https://khalid-saqr.github.io/cerebro/"
    assert {x.text for x in ET.parse(dist/"sitemap.xml").findall(".//{*}loc")}=={base,base+"topics/",base+"connections/",*(r["url"] for r in prod["articles"]),*([base+"scholarly/"] if any(r["pdf"] for r in prod["articles"]) else [])}
    # Discovery surfaces must reference existing public assets, never preview fixtures.
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9","i":"http://www.google.com/schemas/sitemap-image/1.1"}
    assert not ET.parse(preview/"sitemap-images.xml").findall("s:url",ns)
    assert "example.invalid" not in (preview/"llms.txt").read_text()
    images=ET.parse(dist/"sitemap-images.xml").findall("s:url",ns)
    assert {n.findtext("s:loc",namespaces=ns) for n in images}=={r["url"] for r in prod["articles"]}
    from urllib.parse import unquote
    for entry in images:
        article=entry.findtext("s:loc",namespaces=ns)
        locations=entry.findall("i:image/i:loc",ns)
        assert locations and len(locations)==len({n.text for n in locations})
        for n in locations:
            assert n.text.startswith(article) and (dist/unquote(n.text[len(base):])).is_file()
    guide=(dist/"llms.txt").read_text()
    robots=(dist/"robots.txt").read_text()
    assert "User-agent: *\\nAllow: /" in robots
    assert base+"sitemap-images.xml" in robots and base+"sitemap.xml" in robots
    for r in prod["articles"]:
        for rel in ("","article.md","article.jsonld","record.json"):
            assert r["url"]+rel in guide
        if r["pdf"]:
            assert r["pdf"] in guide
    rss=ET.parse(dist/"feed.xml")
    links=rss.findall(".//{http://www.w3.org/2005/Atom}link")
    assert {(n.get("rel"),n.get("href")) for n in links}=={("self",base+"feed.xml"),("hub","https://pubsubhubbub.appspot.com/")}
    for p in dist.rglob("index.html"):
        m=metadata(p); expected="noindex, follow" if p==dist/"scholarly/index.html" and not any(r["pdf"] for r in prod["articles"]) else "index, follow, max-image-preview:large"
        assert m.meta["robots"]==[expected]; assert len(m.links["canonical"])==1
        for graph in m.scripts: check_graph(graph)
    for p in (dist/"articles").glob("*/index.html"):
        html=p.read_text()
        for label in ("References supplied by the author", "AUTHOR-SUPPLIED COVER", "EDITORIAL SIGNATURE", "REVISION "):
            assert label not in html, (p, label)
        if 'id="reference-heading"' in html:
            assert '<h2 id="reference-heading">References</h2>' in html, p
    print(f"PASS: {len(manifest)} complete fixture publication packages; {len(nodes)} global semantic nodes; scholarly PDF text, metadata, citation exports, image dimensions, graph closure, discovery and release isolation")

if __name__=="__main__": validate(Path(sys.argv[1]),Path(sys.argv[2]))
