import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from engine.build import ROOT,records,build
from engine.enrichment import resolve,own_doi,signature
from engine.semantic import build_context,check_graph

class ConsolidationTests(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((ROOT/"site.json").read_text())
        self.a=records(ROOT/"tests/fixtures",self.config,True)
    def test_crossref_and_datacite(self):
        a=self.a[0]; a["references"]=[{"text":"A transverse picoNewton force revealed in anisotropic Womersley flow","doi":"10.1038/s41598-026-47474-x","url":"https://doi.org/10.1038/s41598-026-47474-x"}]
        a["extracted"]["links"]=["https://doi.org/10.5281/zenodo.3275625"]
        a["extracted"]["prose"]="This discusses Womersley flow and scientific integrity."
        a["topics"]=[]
        ctx=build_context(self.config,self.a,False); check_graph(ctx["graph"])
        nodes={n["@id"]:n for n in ctx["graph"]["@graph"]}
        assert nodes["https://doi.org/10.1038/s41598-026-47474-x"]["@type"]=="ScholarlyArticle"
        assert nodes["https://doi.org/10.5281/zenodo.3275625"]["@type"]=="Dataset"
        assert {"@id":"https://doi.org/10.1038/s41598-026-47474-x"} in a["work_node"]["citation"]
        assert {"@id":"https://doi.org/10.5281/zenodo.3275625"} in a["work_node"]["mentions"]
        assert not {"@id":"https://doi.org/10.5281/zenodo.3275625"} in a["work_node"]["citation"]
        assert any(e.get("relation")=="contextual-reading" and any(x["kind"]=="literal-mention" for x in e["evidence"]) for e in a["evidence"])
        assert any(b["articles"] for b in ctx["bridges"])
    def test_unregistered_doi(self):
        a=self.a[0]; a["doi"]="10.1234/not-registered"; a["type"]="preprint"
        with patch("engine.enrichment.resolve",return_value=None):
            with self.assertRaises(ValueError): own_doi(a,False)
    def test_existing_journal_doi_not_relabelled(self):
        a=self.a[0]; a["doi"]="10.1038/s41598-026-47474-x"; a["type"]="preprint"; a["title"]=resolve(a["doi"])["title"]
        with self.assertRaises(ValueError): own_doi(a,False)
    def test_verified_preprint_identity(self):
        a=self.a[0]; a["doi"]="10.1234/test-only"; a["type"]="preprint"
        fake={"title":a["title"],"type":"posted-content","authors":[{"orcid":"0000-0002-3058-2705"}]}
        with patch("engine.enrichment.resolve",return_value=fake):
            self.assertEqual(own_doi(a,False),fake)
            with self.assertRaises(ValueError): own_doi(a,True)
    def test_visual_grammar(self):
        a=self.a[0]; b=copy.deepcopy(a); b["extracted"]["equations"]=[]; a["extracted"]["equations"]=[{"expression":"x^2"}]
        self.assertNotEqual(signature(a),signature(b))
        self.assertIn("<path",signature(a)); self.assertIn("<ellipse",signature(b))
    def test_cover_preservation(self):
        import shutil
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"src"; shutil.copytree(ROOT/"tests/fixtures",src)
            folder=src/"essay-test"; (folder/"figures").mkdir()
            Image.new("RGB",(200,100),"#e61936").save(folder/"figures/cover.png")
            p=folder/"article.md";p.write_text(p.read_text().replace("type: essay","type: essay\ncover:\n  file: figures/cover.png\n  alt: Red test rectangle"))
            out=Path(tmp)/"preview";build(src,out,True)
            h=(out/"articles/essay-test/index.html").read_text()
            assert 'alt="Red test rectangle"' in h
            with Image.open(out/"articles/essay-test/images/square.png") as image:
                self.assertEqual(image.size,(1200,1200))
                self.assertEqual(image.getpixel((600,600)),(230,25,54))
                self.assertEqual(image.getpixel((0,0)),(22,27,33))

if __name__=="__main__":unittest.main()
