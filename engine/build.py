#!/usr/bin/env python3
"""Cerebro Passes 1–2: deterministic, fail-closed static editorial compiler."""
from __future__ import annotations
import argparse
from datetime import date, datetime
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit, unquote
import uuid
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup
try:
    from . import semantic as sem, enrichment as enrich, editorial, manuscript
except ImportError:
    import semantic as sem
    import enrichment as enrich
    import editorial
    import manuscript

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
KINDS = {"essay", "fragment", "analysis", "scientific-inquiry", "working-paper", "technical-report", "preprint"}
SCHOLARLY = {"working-paper", "technical-report", "preprint"}
FIELDS = {"title", "date", "modified", "revision", "type", "status", "description", "abstract", "topics", "language", "references", "doi", "cover", "origin", "manuscript"}
EXTS = {".png", ".jpg", ".jpeg", ".webp"}

class BuildError(ValueError): pass

class StrictLoader(yaml.SafeLoader): pass

def mapping(loader, node, deep=False):
    obj = {}
    for key, value in node.value:
        k = loader.construct_object(key, deep=deep)
        if not isinstance(k, str) or k in obj: raise BuildError(f"Invalid or repeated metadata key: {k}")
        obj[k] = loader.construct_object(value, deep=deep)
    return obj
StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)

def text(value, field, maximum=1000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c)<32 for c in value):
        raise BuildError(f"{field}: expected nonempty single-line text (max {maximum})")
    return value.strip()

def day(value, field):
    if type(value) is date: return value.isoformat()
    if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",value): raise BuildError(f"{field}: use YYYY-MM-DD")
    return date.fromisoformat(value).isoformat()

def parse(path):
    raw = path.read_bytes(); source = raw.decode('utf-8-sig')
    m = re.match(r"\A---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)\Z",source)
    if not m: raise BuildError(f"{path}: YAML front matter required")
    meta = yaml.load(m[1], Loader=StrictLoader)
    if not isinstance(meta,dict) or set(meta)-FIELDS: raise BuildError(f"{path}: invalid metadata fields {set(meta or {})-FIELDS if isinstance(meta,dict) else ''}")
    meta["status"] = meta.get("status", "draft")
    if meta["status"] not in {"draft","published"}: raise BuildError("status must be draft or published")
    meta["title"] = text(meta.get("title"),"title",180)
    meta["type"] = meta.get("type","essay")
    if meta["type"] not in KINDS: raise BuildError("Unknown article type")
    meta["language"] = meta.get("language","en")
    if meta["language"] not in {"en","ar"}: raise BuildError("Supported languages: en, ar")
    meta["date"] = day(meta.get("date"),"date")
    meta["modified"] = day(meta.get("modified",meta["date"]),"modified")
    if meta["modified"]<meta["date"]: raise BuildError("modified precedes publication date")
    meta["revision"] = meta.get("revision",1)
    if type(meta["revision"]) is not int or meta["revision"] < 1: raise BuildError("revision must be a positive integer")
    topics = meta.get("topics",[])
    if not isinstance(topics,list) or len(topics)>12: raise BuildError("topics must be a list of at most 12 terms")
    meta["topics"] = [text(t,"topic",80) for t in topics]
    if len(set(t.casefold() for t in meta["topics"]))!=len(topics): raise BuildError("Repeated topics")
    for field in ("description","abstract"):
        if field in meta: meta[field]=text(meta[field],field,300 if field=="description" else 3000)
    if meta["type"] in SCHOLARLY and meta["status"]=="published" and not meta.get("abstract"): raise BuildError("Published scholarly works require an author-written abstract")
    meta["references"] = sem.normalize_references(meta.get("references", []), text)
    if "origin" in meta:
        o=meta["origin"]
        if not isinstance(o,dict) or not {"url","published_at","medium_id","sha256"} <= set(o) or set(o)-{"url","published_at","medium_id","sha256","media"}: raise BuildError("Invalid archival origin")
        for k in ("url","published_at","medium_id","sha256"): o[k]=text(o[k],"origin "+k,1000)
        u=urlsplit(o["url"])
        if u.scheme!="https" or u.hostname!="medium.com" or not u.path.startswith("/@ksaqr/") or not u.path.endswith("-"+o["medium_id"]) or u.query or u.fragment: raise BuildError("Origin must be the exported author Medium URL")
        if not re.fullmatch(r"[0-9a-f]{12}",o["medium_id"]) or not re.fullmatch(r"[0-9a-f]{64}",o["sha256"]): raise BuildError("Invalid archive identifier or SHA-256")
        dt=datetime.fromisoformat(o["published_at"].replace("Z","+00:00"))
        if dt.tzinfo is None or dt.date().isoformat()!=meta["date"]: raise BuildError("Archived publication date differs from original timestamp")
        if meta["type"] in SCHOLARLY or "doi" in meta: raise BuildError("Medium archival reprints are editorial works")
        media=o.get("media",[])
        if not isinstance(media,list) or len(media)>50: raise BuildError("Invalid archive media")
        for media_item in media:
            if not isinstance(media_item,dict) or set(media_item)!={"url","caption"} or not isinstance(media_item["caption"],str): raise BuildError("Invalid archived media record")
            sem.https_url(media_item["url"])
    if "doi" in meta: meta["doi"]=sem.doi(meta["doi"])
    if "cover" in meta:
        c=meta["cover"]
        if not isinstance(c,dict) or set(c)!={"file","alt"}: raise BuildError("cover requires file and alt")
        c["file"]=text(c["file"],"cover file",240); c["alt"]=text(c["alt"],"cover alt",300)
    if not m[2].strip(): raise BuildError("Empty article body")
    return meta,m[2],raw

def pandoc(args, source):
    result=subprocess.run(["pandoc",*args],input=source,text=True,capture_output=True,check=True)
    if result.stderr.strip(): raise BuildError("Pandoc warning: "+result.stderr.strip())
    return result.stdout

READER="markdown+tex_math_dollars-raw_html-raw_tex-raw_attribute-native_divs-native_spans-fenced_divs-bracketed_spans-header_attributes-link_attributes-fenced_code_attributes-yaml_metadata_block"

def walk(obj):
    if isinstance(obj,dict):
        if "t" in obj: yield obj
        for v in obj.values(): yield from walk(v)
    elif isinstance(obj,list):
        for v in obj: yield from walk(v)

def inline_text(nodes):
    parts=[]
    for n in walk(nodes):
        if n.get("t")=="Str": parts.append(n["c"])
        elif n.get("t") in {"Space","SoftBreak","LineBreak"}: parts.append(" ")
        elif n.get("t")=="Code": parts.append(n["c"][1])
    return "".join(parts).strip()

def local_image(target, folder):
    u=urlsplit(target); p=Path(unquote(u.path))
    if u.scheme or u.netloc or u.query or u.fragment or p.is_absolute() or len(p.parts)<2 or p.parts[0]!="figures" or ".." in p.parts or p.suffix.lower() not in EXTS:
        raise BuildError(f"Use a local PNG/JPEG/WebP image under figures/: {target}")
    src=folder/p
    if src.is_symlink() or not src.is_file() or not src.resolve().is_relative_to(folder.resolve()): raise BuildError(f"Missing or unsafe image: {target}")
    data=src.read_bytes()
    if len(data)>8_000_000: raise BuildError("Figure exceeds 8 MB: "+target)
    good={".png":data.startswith(b"\x89PNG\r\n\x1a\n"),".jpg":data.startswith(b"\xff\xd8\xff"),".jpeg":data.startswith(b"\xff\xd8\xff"),".webp":data[:4]==b"RIFF" and data[8:12]==b"WEBP"}
    if not good[p.suffix.lower()]: raise BuildError("Image format does not match extension: "+target)
    return p, data

def link_ok(s):
    u=urlsplit(s)
    if any(ord(c)<32 for c in s) or "\\" in s: return False
    if u.scheme in ("https","http"): return bool(u.netloc)
    if u.scheme=="mailto": return bool(u.path)
    return not u.scheme and not u.netloc and (s.startswith("#") or s.startswith("../"))

class SafeHTML(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag in {"script","iframe","object","embed","form","input","style","video","audio","svg","base","meta","link"}: raise BuildError("Disallowed generated tag: "+tag)
        for k,v in attrs:
            if k.startswith("on") or k in {"srcdoc","style"}: raise BuildError("Disallowed generated attribute: "+k)
            if k=="href" and (not v or not link_ok(v)): raise BuildError("Unsafe link: "+str(v))
            if k=="src" and (not v or not v.startswith("figures/")): raise BuildError("Unsafe image: "+str(v))

def compile_body(body,meta,folder):
    ast=json.loads(pandoc(["--from="+READER,"--to=json"],body)); images={}
    # The template supplies the sole H1; a matching initial Markdown H1 is redundant.
    blocks=ast["blocks"]
    if blocks and blocks[0]["t"]=="Header" and blocks[0]["c"][0]==1 and inline_text(blocks[0]["c"][2])==meta["title"]: blocks.pop(0)
    if not blocks: raise BuildError("Article has no content after its title")
    for node in walk(blocks):
        typ=node["t"]; c=node.get("c")
        if typ=="Header" and c[0]==1: raise BuildError("Use H2 or lower for body headings")
        if typ=="Link" and not link_ok(c[2][0]): raise BuildError("Unsupported or unsafe link: "+c[2][0])
        if typ=="Image":
            if not inline_text(c[1]): raise BuildError("Every figure needs meaningful alternative text")
            p,data=local_image(c[2][0],folder); images[p.as_posix()]=data; c[2][0]=p.as_posix()
        if typ in {"RawInline","RawBlock"}: raise BuildError("Raw markup is not allowed")
    meta["extracted"]=enrich.inspect_ast(blocks,walk,inline_text)
    if "cover" in meta:
        p,data=local_image(meta["cover"]["file"],folder); images[p.as_posix()]=data; meta["cover"]["file"]=p.as_posix()
    # Pandoc creates inline style attributes on some table cells/columns. Strip only renderer-generated styles using its AST-independent output filter.
    html=pandoc(["--from=json","--to=html5","--mathml","--wrap=none","--no-highlight"],json.dumps(ast,ensure_ascii=False))
    html=re.sub(r' style="(?:text-align: (?:left|right|center);?|width: [0-9.]+%;?)"','',html)
    if meta.get("manuscript"): html=manuscript.anchor_references(html,len(meta["references"]))
    SafeHTML().feed(html)
    plain=" ".join(inline_text([block]) for block in blocks)
    first=next((inline_text([b]) for b in blocks if b["t"] in {"Para","Plain"} and inline_text([b])),plain)
    excerpt=first if len(first)<=240 else first[:240].rsplit(" ",1)[0]+"…"
    desc=meta.get("description") or (meta.get("abstract", "")[:280] if meta.get("abstract") else excerpt) or meta["title"]
    return html, images, desc, max(1,round(len(plain.split())/220))

def art(seed):
    digest=hashlib.sha256(seed.encode()).digest(); palette=[("#bce8c7","#53796f"),("#ffc9a6","#8b695a"),("#c2d4ff","#69799e"),("#f0dca4","#927c48")]; accent,muted=palette[digest[0]%4]
    import math
    paths=[]
    for i in range(27):
        pts=[]
        for j in range(121):
            x=j*8; t=x/960; y=20+i*12+math.sin(t*(5+digest[1]%7)+i*.18)*36*math.exp(-((t-.5)*2.6)**2)+math.sin(t*14+i*.12)*12
            pts.append(f"{'M' if j==0 else 'L'}{x} {y:.2f}")
        paths.append(f'<path d="{" ".join(pts)}" fill="none" stroke="{accent if i%7==0 else muted}" stroke-width="{1.6 if i%7==0 else .7}" opacity="{.85 if i%7==0 else .58}"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360"><rect width="960" height="360" fill="#161b21"/>'+''.join(paths)+'</svg>'

def records(source,config,preview=False):
    result=[]
    for entry in source.iterdir():
        if entry.is_dir() and not (entry/"article.md").is_file(): raise BuildError("Article folder is missing article.md: "+entry.name)
        if entry.is_file() and entry.name!="README.md": raise BuildError("Upload article.md inside a permanent slug folder: "+entry.name)
    for path in sorted(source.glob("*/article.md")):
        slug=path.parent.name
        if not SLUG.fullmatch(slug) or path.is_symlink() or path.parent.is_symlink(): raise BuildError("Invalid or unsafe article directory: "+slug)
        meta,body,raw=parse(path)
        if meta["status"]!="published": continue
        source_files=manuscript.load(meta,body,path.parent,sem.normalize_references,text) if meta.get("manuscript") else {}
        if source_files and preview: raise BuildError("Authored manuscript packages cannot be used as synthetic preview fixtures")
        html,images,desc,minutes=compile_body(body,meta,path.parent)
        stable=str(uuid.uuid5(uuid.NAMESPACE_URL,config["base_url"]+"articles/"+slug+"/"))
        fingerprint=hashlib.sha256(raw)
        for p,b in sorted(images.items()): fingerprint.update(p.encode()+b"\0"+b)
        for p,b in sorted(source_files.items()): fingerprint.update(p.encode()+b"\0"+b)
        result.append(dict(meta,source_files=source_files,slug=slug,id=stable,url=config["base_url"]+"articles/"+slug+"/",description=desc,html=Markup(html),images=images,minutes=minutes,fingerprint=fingerprint.hexdigest(),preview=preview,raw=raw))
    return sorted(result,key=lambda r:(r["date"],r["slug"]),reverse=True)

def manifest(records):
    return {r["slug"]:{k:r[k] for k in ("id","url","date","modified","revision","fingerprint")} for r in records}

def protect(previous,current):
    for slug,old in previous.items():
        if slug not in current: raise BuildError("Published URL may not disappear or change slug: "+slug)
        new=current[slug]
        if any(old[k]!=new[k] for k in ("id","url","date")): raise BuildError("Published identity changed: "+slug)
        if new["modified"]<old["modified"] or new["revision"]<old["revision"]: raise BuildError("Revision history moved backwards: "+slug)
        if new["fingerprint"]!=old["fingerprint"] and new["revision"]<=old["revision"]: raise BuildError("Edited publication must increment revision: "+slug)

def write(path,contents):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(contents,encoding="utf-8",newline="\n")

class PageLinks(HTMLParser):
    def __init__(self): super().__init__(); self.ids=[]; self.links=[]; self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag=="h1": self.h1+=1
        for k in ("href","src"):
            if k in a: self.links.append(a[k])

def check_links(stage):
    pages={}
    for path in stage.rglob("*.html"):
        parser=PageLinks(); parser.feed(path.read_text()); pages[path.resolve()]=parser
        if parser.h1!=1 or len(parser.ids)!=len(set(parser.ids)): raise BuildError("Invalid H1 or duplicate anchor: "+str(path))
    for path,parser in pages.items():
        for value in parser.links:
            u=urlsplit(value)
            if u.scheme or u.netloc: continue
            target=(path.parent/unquote(u.path)).resolve() if u.path else path
            if target.is_dir(): target=target/"index.html"
            if not target.is_relative_to(stage.resolve()) or not target.is_file(): raise BuildError("Broken local URL: "+value+" in "+str(path))
            if u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids: raise BuildError("Broken anchor: "+value)

def build(source,out,preview=False,previous=None):
    config=json.loads((ROOT/"site.json").read_text()); articles=records(source,config,preview)
    if previous: protect(json.loads(previous.read_text()),manifest(articles))
    context=sem.build_context(config,articles,preview)
    env=Environment(loader=FileSystemLoader(ROOT/"templates"),autoescape=select_autoescape(["html"]),undefined=StrictUndefined,trim_blocks=True,lstrip_blocks=True)
    env.filters["json_script"]=lambda obj: Markup(sem.json_script(obj))
    out=out.resolve(); source=source.resolve()
    if out==ROOT or out==source or out in ROOT.parents or out in source.parents or source in out.parents: raise BuildError("Unsafe output directory")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cerebro-",dir=out.parent) as temp:
        stage=Path(temp)/"site"; stage.mkdir(); shutil.copytree(ROOT/"assets",stage/"assets")
        shared=dict(site=config,preview=preview,context=context)
        sem.raster((ROOT/"assets/field.svg").read_text(),stage/"assets/social.png",1200,630)
        write(stage/"index.html",env.get_template("index.html").render(**shared,articles=articles,title="Cerebro — Thinking in public",description="An independent intellectual publication by Khalid Saqr.",prefix="",canonical=config["base_url"],lang="en",graph=context["home_graph"]))
        write(stage/"scholarly/index.html",env.get_template("directory.html").render(**shared,articles=[a for a in articles if a["scholarly"]],title="Scholarly publications | Cerebro",description="Independent working papers, technical reports and preprints.",prefix="../",canonical=config["base_url"]+"scholarly/",lang="en",graph=context["scholarly_graph"],mode="scholarly"))
        write(stage/"topics/index.html",env.get_template("directory.html").render(**shared,articles=articles,title="Subject index | Cerebro",description="Browse the publication record by explicitly declared subjects.",prefix="../",canonical=config["base_url"]+"topics/",lang="en",graph=context["topics_graph"],mode="topics"))
        write(stage/"connections/index.html",env.get_template("connections.html").render(**shared,title="Connected research | Cerebro",description="Original Cerebro publications linked to reviewed research entities.",prefix="../",canonical=config["base_url"]+"connections/",lang="en",graph=context["bridge_graph"],mode="connections"))
        for r in articles:
            folder=stage/"articles"/r["slug"]; folder.mkdir(parents=True)
            signature=editorial.signature(r) or enrich.signature(r)
            write(folder/"signature.svg",signature)
            if r.get("cover"): enrich.cover_images(r["images"][r["cover"]["file"]],folder,sem.RATIOS+[("social.png",1200,630)])
            else: sem.images(signature,folder)
            sem.exports(r,folder,preview)
            for p,b in r["source_files"].items():
                target=folder/p; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(b)
            if r.get("manuscript"): manuscript.original_pdf(r,folder)
            for p,b in r["images"].items():
                target=folder/p; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(b)
            write(folder/"index.html",env.get_template("article.html").render(**shared,a=r,title=r["seo_title"]+" | Cerebro",description=r["seo_description"],prefix="../../",canonical=r["url"],lang=r["language"],graph=r["graph"]))
        sem.pdfs(env,articles,stage,preview)
        sem.discovery(stage,config,articles,context,preview)
        write(stage/".nojekyll","")
        write(stage/"manifest.json",json.dumps(manifest(articles),ensure_ascii=False,indent=2,sort_keys=True)+"\n")
        check_links(stage)
        # This is a review build; actual release is intentionally gated until Pass 3.
        if out.exists():
            if not (out/"manifest.json").is_file(): raise BuildError("Refusing to replace unrecognised output directory")
            shutil.rmtree(out)
        stage.rename(out)
    print(f"Built {len(articles)} articles; {'fixture preview' if preview else 'publication build'}: {out}")
    return articles

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--source",type=Path,default=ROOT/"articles"); parser.add_argument("--out",type=Path,default=ROOT/"dist"); parser.add_argument("--preview",action="store_true"); parser.add_argument("--previous",type=Path); args=parser.parse_args()
    if not args.preview and args.source.resolve()!=(ROOT/"articles").resolve(): parser.error("Non-production source requires --preview")
    try: build(args.source,args.out,args.preview,args.previous)
    except (BuildError,ValueError,yaml.YAMLError,subprocess.CalledProcessError,OSError) as e: parser.exit(1,f"Cerebro build rejected: {e}\n")
if __name__=="__main__": main()
