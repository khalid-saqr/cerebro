"""Article-level SEO and editorial integrity gate. Does not predict ranking."""
import sys,json,hashlib,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from collections import Counter
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_semantic import metadata
from check_semantic import size_png
ROOT=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]).resolve()
data=json.loads((ROOT/"data/editorial-seo.json").read_text())
site=json.loads((ROOT/"site.json").read_text())
g=json.loads((root/"knowledge-graph.jsonld").read_text())
nodes={n["@id"]:n for n in g["@graph"]}
catalogue=json.loads((root/"publications.json").read_text())["articles"]
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True);self.title="";self.h1="";self.in_title=False;self.in_h1=False;self.links=[];self.ids=set();self.feed(s)
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=="title":self.in_title=True
        if t=="h1":self.in_h1=True
        if "id" in a:self.ids.add(a["id"])
        if t=="a":self.links.append(a.get("href",""))
    def handle_endtag(self,t):
        if t=="title":self.in_title=False
        if t=="h1":self.in_h1=False
    def handle_data(self,d):
        if self.in_title:self.title+=d
        if self.in_h1:self.h1+=d
titles=set();descs=set();art=set();rows=[]
home=Page((root/"index.html").read_text());topics=Page((root/"topics/index.html").read_text())
rss=ET.parse(root/"feed.xml")
assert {x.text for x in rss.findall(".//item/link")}=={a["url"] for a in catalogue}
for a in catalogue:
    slug=urlsplit(a["url"]).path.rstrip("/").split("/")[-1]
    folder=root/"articles"/slug
    r=json.loads((folder/"record.json").read_text())
    m=metadata(folder/"index.html");p=Page((folder/"index.html").read_text())
    work=nodes[r["entity_id"]]
    expected=r["seo"]
    assert p.title==expected["title"]+" | Cerebro" and p.h1==r["title"]
    assert m.meta["description"]==[expected["description"]]
    assert p.title not in titles and expected["description"] not in descs
    titles.add(p.title);descs.add(expected["description"])
    assert m.links["canonical"]==[r["url"]]
    robots="index, follow, max-image-preview:large" if site["release_enabled"] else "noindex, nofollow"
    assert m.meta["robots"]==[robots]
    assert m.meta["og:title"]==[r["title"]] and m.meta["og:description"]==[expected["description"]]
    assert m.meta["twitter:description"]==[expected["description"]]
    assert work["headline"]==r["title"] and work["description"]==expected["description"]
    assert work["author"]=={"@id":site["author"]["id"]}
    assert "articles/"+slug+"/" in home.links and "../articles/"+slug+"/" in topics.links
    assert work["datePublished"]==r["date"] and work["dateModified"]==r["modified"]
    assert (folder/"article.md").read_bytes()==(ROOT/"articles"/slug/"article.md").read_bytes()
    assert m.meta["og:image"]==[r["url"]+"images/social.png"]
    assert m.meta["og:image:alt"]==[r["image_alt"]]
    assert len(work["image"])==3
    for name,w,h in [("social.png",1200,630),("wide.png",1200,675),("standard.png",1200,900),("square.png",1200,1200)]:
        image=folder/"images"/name
        assert size_png(image)==(w,h)
        assert image.stat().st_size<=1_500_000,(slug,name,"image budget")
        with Image.open(image) as im: im.verify()
    h=hashlib.sha256((folder/"images/social.png").read_bytes()).hexdigest()
    assert h not in art;art.add(h)
    if slug in data["articles"]:
        assert expected["reviewed"] and expected["artwork"]==data["articles"][slug]["art"]
        assert r["editorial_review"]["status"]=="partial-source-review"
        assert "editorial-review" in p.ids
        assert "#collection-"+expected["collection"] in " ".join(home.links)
        assert work["@type"]=="BlogPosting"
        assert work["isBasedOn"]==r["origin"]["url"] and r["origin"]["url"] in p.links
        assert work["datePublished"]==r["origin"]["published_at"][:10]
    assert len((folder/"index.html").read_bytes())<=200_000,slug
    rows.append({"slug":slug,"title":p.title,"description":expected["description"],"reviewed":expected["reviewed"],"html_bytes":(folder/"index.html").stat().st_size,"social_image_bytes":(folder/"images/social.png").stat().st_size,"status":"technical-pass","ranking":"not measured"})
for c in data["concepts"]:
    matches=[n for n in nodes.values() if n["@type"]=="DefinedTerm" and n.get("name")==c["term"]]
    assert len(matches)==1 and matches[0]["description"]==c["definition"]
    node=matches[0]
    assert urlsplit(node["@id"]).fragment in topics.ids
    a=next(x for x in catalogue if x["url"].endswith("/"+c["slug"]+"/"))
    assert {"@id":node["@id"]} in nodes[a["entity_id"]]["about"]
    ev=json.loads((root/"articles"/c["slug"]/"semantic-evidence.json").read_text())["relations"]
    assert any(e.get("target")==node["@id"] and e.get("relation")=="concept-discussed" for e in ev)
for c in data["collections"]:
    assert "collection-"+c["id"] in topics.ids
report={"release_enabled":site["release_enabled"],"articles":rows,"concepts":len(data["concepts"]),"collections":len(data["collections"]),"limitations":["No ranking or indexing measurement","Original external canonicals not changed","Partial source review, not full fact-check","Decorative subject-specific illustrations, not data"]}
(root/"seo-qualification.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(f"PASS: {len(rows)} article SEO packages, {len(data['concepts'])} evidence-backed concepts, {len(data['collections'])} curated reading paths, distinct metadata and image assets; indexing gate remains {site['release_enabled']}")
