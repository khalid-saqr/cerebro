import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from engine.build import ROOT, BuildError, build, parse, protect, manifest, records

CONFIG=json.loads((ROOT/'site.json').read_text())
FIXTURES=ROOT/'tests/fixtures'

def treehash(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        self.source=self.root/'source'; shutil.copytree(FIXTURES,self.source)
        self.out=self.root/'out'
    def tearDown(self): self.temp.cleanup()
    def render(self): return build(self.source,self.out,True)
    def mutate(self,old,new):
        p=self.source/'essay-test/article.md'; p.write_text(p.read_text().replace(old,new))
    def test_determinism_and_features(self):
        self.render(); first=treehash(self.out); self.render(); self.assertEqual(first,treehash(self.out))
        m=(self.out/'articles/mathematics-test/index.html').read_text(); self.assertIn('<math',m); self.assertIn('<table>',m); self.assertIn('<pre',m)
        essay=(self.out/'articles/essay-test/index.html').read_text(); self.assertIn('footnotes',essay); self.assertIn('noindex, nofollow',essay); self.assertIn('Editorial test fixture',essay); self.assertNotIn('rel="canonical"',essay)
        self.assertIn('Abstract',(self.out/'articles/working-paper-test/index.html').read_text())
    def test_draft_exclusion(self):
        self.mutate('status: published','status: draft'); self.assertEqual(len(self.render()),2); self.assertFalse((self.out/'articles/essay-test').exists())
    def test_implicit_draft(self):
        self.mutate('status: published\n',''); self.assertEqual(len(self.render()),2)
    def test_stable_identifier_and_revision(self):
        old=manifest(self.render()); self.mutate('A thought experiment about explanations','A revised title'); new=manifest(self.render()); self.assertEqual(old['essay-test']['id'],new['essay-test']['id']); self.assertEqual(old['essay-test']['url'],new['essay-test']['url'])
        with self.assertRaises(BuildError): protect(old,new)
        self.mutate('type: essay','type: essay\nrevision: 2'); protect(old,manifest(self.render()))
    def test_slug_and_date_immutability(self):
        old=manifest(self.render()); self.mutate('date: 2026-12-08','date: 2026-12-09'); self.mutate('type: essay','type: essay\nrevision: 2')
        with self.assertRaises(BuildError): protect(old,manifest(self.render()))
        (self.source/'essay-test').rename(self.source/'other-slug')
        with self.assertRaises(BuildError): protect(old,manifest(self.render()))
    def test_duplicate_metadata(self):
        self.mutate('type: essay','type: essay\ntype: fragment')
        with self.assertRaises(BuildError): self.render()
    def test_unknown_metadata(self):
        self.mutate('type: essay','type: essay\nstatuss: published')
        with self.assertRaises(BuildError): self.render()
    def test_required_scholarly_abstract(self):
        self.mutate('type: essay','type: working-paper')
        with self.assertRaises(BuildError): self.render()
    def test_unsafe_link(self):
        self.mutate('A reader encounters','[unsafe](javascript:alert(1)) A reader encounters')
        with self.assertRaises(BuildError): self.render()
    def test_raw_script_is_not_executed(self):
        self.mutate('A reader encounters','<script>alert(1)</script> A reader encounters'); self.render(); h=(self.out/'articles/essay-test/index.html').read_text(); self.assertNotIn('<script>',h)
    def test_missing_image(self):
        self.mutate('A reader encounters','![Missing figure](figures/no.png) A reader encounters')
        with self.assertRaises(BuildError): self.render()
    def test_invalid_does_not_replace_last_build(self):
        self.render(); old=treehash(self.out); self.mutate('type: essay','type: nonsense')
        with self.assertRaises(BuildError): self.render()
        self.assertEqual(old,treehash(self.out))
    def test_empty_production(self):
        empty=self.root/'empty'; empty.mkdir(); build(empty,self.out); self.assertEqual(json.loads((self.out/'manifest.json').read_text()),{}); self.assertNotIn('Editorial test fixture',(self.out/'index.html').read_text())
    def test_image_and_alt_text(self):
        import base64
        p=self.source/'essay-test/figures'; p.mkdir(); (p/'dot.png').write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+Wv1sAAAAASUVORK5CYII='))
        self.mutate('A reader encounters','![A one-pixel fixture](figures/dot.png) A reader encounters'); self.render(); self.assertTrue((self.out/'articles/essay-test/figures/dot.png').exists()); self.mutate('A one-pixel fixture','')
        with self.assertRaises(BuildError): self.render()
    def test_rtl(self):
        self.mutate('type: essay','type: essay\nlanguage: ar'); self.render(); self.assertIn('lang="ar" dir="rtl"',(self.out/'articles/essay-test/index.html').read_text())


    def test_semantic_registry_uses_canonical_identity(self):
        from engine.semantic import build_context, check_graph
        a=records(self.source,CONFIG,True)
        a[0]["topics"]=["Womersley flow","Model validity"]
        ctx=build_context(CONFIG,a,False)
        check_graph(ctx["graph"])
        by_id={n["@id"]:n for n in ctx["graph"]["@graph"]}
        self.assertIn(CONFIG["author"]["id"],by_id)
        self.assertIn("https://knowdyn.github.io/VascuQuest/#software",by_id)
        self.assertIn("https://khalid-saqr.github.io/knowledge/womersley-flow/#page",by_id)
        self.assertEqual(a[0]["work_node"]["author"],{"@id":CONFIG["author"]["id"]})
        self.assertNotIn("citation",a[0]["work_node"]) if not a[0]["references"] else None
        self.assertTrue(a[0]["external_context"])
    def test_reference_validation(self):
        from engine.semantic import normalize_references
        from engine.build import text
        entry=normalize_references([{"text":"Author-supplied reference","doi":"https://doi.org/10.1038/S41598-026-47474-X"}],text)
        self.assertEqual(entry[0]["url"],"https://doi.org/10.1038/s41598-026-47474-x")
        for bad in [[{"text":"x","doi":"fake"}],[{"text":"x","url":"javascript:alert(1)"}],[{"text":"x","doi":"10.1234/example","url":"https://example.org/"}],[{"text":"x"},{"text":"X"}]]:
            with self.assertRaises(ValueError): normalize_references(bad,text)
    def test_preview_entity_isolation(self):
        from engine.semantic import build_context, PREVIEW_BASE
        a=records(self.source,CONFIG,True)
        a[0]["topics"]=["Womersley flow"]
        ctx=build_context(CONFIG,a,True)
        self.assertTrue(all(n["@id"].startswith(PREVIEW_BASE) for n in ctx["graph"]["@graph"]))
        self.assertFalse(a[0]["external_context"])
    def test_json_script_escape(self):
        from engine.semantic import json_script
        payload={"value":"</script><script>alert(1)</script>"}
        s=json_script(payload)
        self.assertNotIn("</script>",s)
        self.assertEqual(json.loads(s),payload)


    def test_archive_media_does_not_shadow_body(self):
        p=self.root/"article.md"
        p.write_text("""---
title: Archive test
date: '2025-01-01'
status: published
origin:
  url: https://medium.com/@ksaqr/archive-test-012345abcdef
  published_at: '2025-01-01T00:00:00Z'
  medium_id: 012345abcdef
  sha256: 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'
  media:
    - url: https://example.org/image.png
      caption: Original caption
---
Original text.
""")
        meta,body,raw=parse(p)
        self.assertEqual(body.strip(),"Original text.")
        self.assertEqual(meta["origin"]["media"][0]["caption"],"Original caption")

if __name__=='__main__': unittest.main()


