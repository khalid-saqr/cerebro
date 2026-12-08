"""Stress-test existing published technical prose without republishing it."""
import hashlib,json,subprocess,tempfile
from pathlib import Path
from urllib.request import urlopen,Request
import sys
import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.build import build,records,ROOT
from engine.enrichment import resolve
from engine.semantic import build_context

URL="https://raw.githubusercontent.com/KNOWDYN/VascuQuest/44eed006857562c248abca46fb9cbcaad2ca7518/docs/SCIENTIFIC_MODEL.md"
SHA="b2ea84d6b01edaf17f35b353f663336f11a5e306"
with urlopen(Request(URL,headers={"User-Agent":"Cerebro qualification"}),timeout=30) as r: raw=r.read()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==SHA,"Pinned source integrity mismatch"
body=raw.decode()
assert body.startswith("# VascuQuest 1.0 scientific model\n")
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"source"; article=src/"existing-scientific-document";article.mkdir(parents=True)
    meta={"title":"VascuQuest 1.0 scientific model","date":"2026-12-08","type":"technical-report","status":"published","abstract":"Existing VascuQuest documentation used only for a compiler stress test, not a new manuscript or authored abstract.","description":"Nonpublication stress test from a pinned existing public source.","topics":["Scientific integrity","Vascular mechanics"]}
    (article/"article.md").write_text("---\n"+yaml.safe_dump(meta,sort_keys=False)+"---\n"+body)
    out=Path(tmp)/"preview"; result=build(src,out,True)
    folder=out/"articles/existing-scientific-document"
    assert len(body.split())>1000
    html=(folder/"index.html").read_text()
    assert "22. Scope boundaries" in html and "ScientificResult" in html
    assert "noindex, nofollow" in html and "Editorial test fixture" in html
    evidence=json.loads((folder/"semantic-evidence.json").read_text())
    assert any(x.get("target")=="https://doi.org/10.5281/zenodo.3275625" and x.get("status")=="registry-verified" for x in evidence["relations"]),evidence
    info=subprocess.check_output(["pdfinfo",str(folder/"article.pdf")],text=True)
    assert "Tagged:" in info and "yes" in info.split("Tagged:")[1].splitlines()[0]
    txt=subprocess.check_output(["pdftotext",str(folder/"article.pdf"),"-"],text=True)
    assert "Scope boundaries" in txt and "ScientificResult" in txt
    assert not (ROOT/"articles/existing-scientific-document").exists()
    print("PASS: pinned real VascuQuest document, "+str(len(body.split()))+" words, 22 sections, tagged PDF and verified PWDB mention; no publication or source changes")
