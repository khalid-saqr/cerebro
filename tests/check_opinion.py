"""Full source preservation, bibliographic order and both searchable PDFs."""
import sys,json,hashlib,re,subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import manuscript
from engine.build import parse
slug="why-does-ai-keep-warning-us-about-ai"
root=Path(sys.argv[1]).resolve()
p=root/"articles"/slug
rec=json.loads((p/"record.json").read_text())
source=ROOT/"articles"/slug
for name,digest in (("cacm_opinion_corrected.tex","40f883da06d891c78f4734c8fa75ff410f41e49ccc4d8a68efb6cbc2bd8c6750"),("references.bib","96ad1ff9c680867e84d4c2c3617e6745b7974cf6b5bbeeb6c23e9b9349a8c40a")):
    b=(p/"source"/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest and b==(source/"source"/name).read_bytes()
meta,body,raw=parse(source/"article.md")
assert (p/"article.md").read_bytes()==raw
title,abstract,expected,refs=manuscript.convert((p/"source/cacm_opinion_corrected.tex").read_text())
assert title==rec["title"] and abstract==meta["abstract"] and body.strip()==expected.strip()
assert len(refs)==len(rec["references"])==33
assert rec["type"]=="preprint" and rec["date"]=="2026-12-08"
html=(p/"index.html").read_text()
assert "Opinion preprint" in html and "No journal acceptance or peer review is asserted." in html
assert all(html.count(f'id="reference-{i}"')==1 for i in range(1,34))
assert len(re.findall(r'href="#reference-\d+"',html))==33
assert "Generative AI Use Disclosure" in html
assert f'content="{rec["url"]}article.pdf"' in html
assert "citation_author_institution" in html and "citation_doi" not in html
assert 'href="../articles/'+slug+'/"' in (root/"scholarly/index.html").read_text()
assert rec["url"] in {x.text for x in ET.parse(root/"sitemap.xml").findall(".//{*}loc")}
assert "https://khalid-saqr.github.io/cerebro/scholarly/" in {x.text for x in ET.parse(root/"sitemap.xml").findall(".//{*}loc")}
def norm(s):
    return " ".join(s.replace("­","").replace("ﬁ","fi").replace("ﬂ","fl").split())
for file in ("article.pdf","article-original.pdf"):
    info=subprocess.check_output(["pdfinfo",str(p/file)],text=True)
    txt=subprocess.check_output(["pdftotext",str(p/file),"-"],text=True)
    assert title in norm(txt) and "Khalid Saqr" in txt
    assert "Generative AI Use Disclosure" in norm(txt) and "The expectations game" in norm(txt)
    if file=="article.pdf": assert re.search(r"Tagged:\s+yes",info)
    assert (p/file).stat().st_size<5_000_000
ev=json.loads((p/"semantic-evidence.json").read_text())["relations"]
assert len([e for e in ev if e.get("relation")=="citation" and e.get("status")=="registry-verified"])==6
g=json.loads((p/"article.jsonld").read_text())
n=next(n for n in g["@graph"] if n["@id"]==rec["entity_id"])
assert n["@type"]=="ScholarlyArticle" and n["genre"]=="Opinion preprint"
assert n["author"]=={"@id":"https://khalid-saqr.github.io/#khalid-saqr"}
assert len(n["citation"])==39
print("PASS: first genuine Opinion preprint; exact source hashes, lossless manuscript conversion, 33 numbered linked references, 6 verified DOI identities, tagged and original searchable PDFs, correct author and scholarly discovery.")
