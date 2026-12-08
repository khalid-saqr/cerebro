"""Conservative lexical evidence, DOI registry resolution and publication artwork.

Network lookups are opt-in (CI enables them); repeatable builds use reviewed
snapshots. Registry metadata establishes identity, not truth of a citation.
"""
from __future__ import annotations
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import unicodedata
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT=Path(__file__).resolve().parents[1]
CACHE=json.loads((ROOT/"data/doi-registry.json").read_text())
RUNTIME={}
DOI_PATTERN=re.compile(r"10\.\d{4,9}/[^\s<>\"{}]+",re.I)
ORCID="0000-0002-3058-2705"

def norm(s): return " ".join(unicodedata.normalize("NFKC",s).casefold().split())
def plain(s): return html.unescape(re.sub(r"<[^>]+>","",str(s))).strip()

def get_json(url):
    req=Request(url,headers={"User-Agent":"Cerebro scholarly metadata resolver (https://github.com/khalid-saqr/cerebro)","Accept":"application/json"})
    try:
        with urlopen(req,timeout=15) as r: return json.load(r)
    except HTTPError as e:
        if e.code==404: return None
        raise ValueError(f"DOI registry request failed ({e.code}): {url}") from e
    except (URLError,TimeoutError) as e: raise ValueError(f"DOI registry unavailable: {url}") from e

def resolve(doi):
    doi=doi.lower()
    if doi in CACHE: return CACHE[doi]
    if doi in RUNTIME: return RUNTIME[doi]
    if os.environ.get("CEREBRO_RESOLVE_DOI")!="1": return None
    suffix=quote(doi,safe="")
    c=get_json("https://api.crossref.org/works/"+suffix)
    if c:
        m=c["message"]
        if m.get("DOI","").lower()!=doi or not m.get("title"): raise ValueError("Crossref identity mismatch or missing title: "+doi)
        date=m.get("published",{}).get("date-parts",[[None]])[0]
        result={"agency":"Crossref","doi":doi,"title":plain(m["title"][0]),"type":m.get("type",""),"year":date[0],"authors":[{"name":plain(" ".join(filter(None,[a.get("given"),a.get("family"),a.get("name")]))),"orcid":a.get("ORCID","").removeprefix("https://orcid.org/") or None} for a in m.get("author",[])],"source":"https://api.crossref.org/works/"+suffix}
    else:
        d=get_json("https://api.datacite.org/dois/"+suffix)
        if not d: RUNTIME[doi]=None; return None
        m=d["data"]["attributes"]
        if m.get("doi","").lower()!=doi or not m.get("titles"): raise ValueError("DataCite identity mismatch or missing title: "+doi)
        result={"agency":"DataCite","doi":doi,"title":plain(m["titles"][0]["title"]),"type":m.get("types",{}).get("resourceTypeGeneral",""),"year":m.get("publicationYear"),"authors":[{"name":plain(a.get("name","")),"orcid":next((i.get("nameIdentifier","").removeprefix("https://orcid.org/") for i in a.get("nameIdentifiers",[]) if i.get("nameIdentifierScheme","").upper()=="ORCID"),None)} for a in m.get("creators",[])],"source":"https://api.datacite.org/dois/"+suffix}
    RUNTIME[doi]=result
    return result

def own_doi(a,preview):
    if not a.get("doi"): return None
    if preview: raise ValueError("Qualification fixtures must not assert an externally registered publication DOI")
    if a["type"] not in {"working-paper","technical-report","preprint"}: raise ValueError("External scholarly DOI requires a scholarly publication class")
    m=resolve(a["doi"])
    if not m: raise ValueError("Publication DOI must be registered and resolved: "+a["doi"])
    if norm(m["title"])!=norm(a["title"]) or not any(x["orcid"]==ORCID for x in m["authors"]):
        raise ValueError("Publication DOI title or author ORCID does not match")
    # Avoid relabelling an existing journal article or unrelated data deposit.
    if m["type"].casefold() not in {"posted-content","report","preprint","text","publication","workingpaper"}:
        raise ValueError("Publication DOI is not an eligible report/preprint deposit")
    return m

def work_node(m):
    kind=m["type"].casefold()
    typ="Dataset" if kind=="dataset" else "SoftwareSourceCode" if kind=="software" else "ScholarlyArticle" if kind=="journal-article" else "CreativeWork"
    u="https://doi.org/"+m["doi"]
    n={"@id":u,"@type":typ,"name":m["title"],"url":u,"identifier":m["doi"]}
    if m.get("year"): n["datePublished"]=str(m["year"])
    people=[]
    for a in m["authors"]:
        if not a["name"]: continue
        p={"@type":"Person","name":a["name"]}
        if a.get("orcid"): p["sameAs"]="https://orcid.org/"+a["orcid"]
        people.append(p)
    if people: n["author"]=people
    return n

def inspect_ast(blocks,walk,inline_text):
    # Exclude code, formula text, citations and markup from lexical prose matching.
    chunks=[]; math=[]; links=[]
    def visit(obj):
        if isinstance(obj,list):
            for x in obj: visit(x)
        elif isinstance(obj,dict):
            t=obj.get("t"); c=obj.get("c")
            if t=="Str": chunks.append(c)
            elif t in {"Space","SoftBreak","LineBreak"}: chunks.append(" ")
            elif t=="Math":
                math.append({"notation":"LaTeX","expression":c[1],"display":c[0]["t"]=="DisplayMath"}); chunks.append(" ")
            elif t=="Code":
                if DOI_PATTERN.fullmatch(c[1]): links.append("https://doi.org/"+c[1])
                chunks.append(" ")
            elif t in {"CodeBlock","RawInline","RawBlock"}: chunks.append(" ")
            elif t=="Link":
                links.append(c[2][0]); visit(c[1]); chunks.append(" ")
            elif t=="Image": chunks.append(" ")
            else:
                if t in {"Para","Plain","Header"}: chunks.append("\n")
                for v in obj.values(): visit(v)
                if t in {"Para","Plain","Header"}: chunks.append("\n")
    visit(blocks)
    return {"prose":"".join(chunks),"equations":math,"links":links}

def matches(a,mappings):
    prose=a["extracted"]["prose"]
    zones=[("title",a["title"]),("abstract",a.get("abstract","")),("body",prose)]
    declared={norm(t) for t in a["topics"]}
    results={}
    for mapping in mappings:
        # Reviewed multiword aliases may be matched literally in prose;
        # generic single-word topics are only used when author-declared.
        for alias in mapping["topics"]:
            evidence=[]
            if norm(alias) in declared: evidence.append({"kind":"declared-topic","value":alias})
            if " " in alias:
                regex=re.compile(r"(?<!\w)"+r"\s+".join(re.escape(w) for w in alias.split())+r"(?!\w)",re.I)
                for zone,content in zones:
                    hit=regex.search(content)
                    if hit: evidence.append({"kind":"literal-mention","zone":zone,"value":hit.group(0)})
            if evidence:
                for resource in mapping["resources"]:
                    row=results.setdefault(resource["@id"],{"resource":resource,"evidence":[]})
                    row["evidence"].extend(evidence)
    # Explicit links to reviewed resources are a separate, stronger lexical signal.
    for mapping in mappings:
        for resource in mapping["resources"]:
            if resource["url"] in a["extracted"]["links"]:
                row=results.setdefault(resource["@id"],{"resource":resource,"evidence":[]})
                row["evidence"].append({"kind":"explicit-link","value":resource["url"]})
    return list(results.values())

def doi_links(a):
    ids=set()
    for link in a["extracted"]["links"]:
        u=urlsplit(link)
        if u.hostname in {"doi.org","dx.doi.org"}:
            s=unquote(u.path.lstrip("/"))
            if DOI_PATTERN.fullmatch(s): ids.add(s.lower())
    # Bare DOI mentions are navigation evidence, not citations. Strip only
    # sentence punctuation; explicit reference DOI is preserved verbatim.
    for hit in DOI_PATTERN.finditer(a["extracted"]["prose"]):
        ids.add(hit.group(0).rstrip(".,;:)]").lower())
    return ids

def enrich(a,reg,preview):
    a["evidence"]=[]; a["identified_nodes"]=[]; a["citation_nodes"]=[]; a["mentioned_nodes"]=[]
    a["own_record"]=own_doi(a,preview)
    hits=matches(a,reg["mappings"])
    if not preview:
        for hit in hits:
            n=hit["resource"]
            a["evidence"].append({"target":n["@id"],"relation":"contextual-reading","evidence":hit["evidence"],"registry_sources":reg["sources"]})
    # Preview never emits real entities. Resolve reference identities in
    # real-source stress tests separately, but do not assert fixture authorship.
    explicit={r["doi"] for r in a["references"] if "doi" in r}
    for key in sorted(explicit | doi_links(a)):
        m=resolve(key)
        relation="citation" if key in explicit else "doi-mention"
        record={"target":"https://doi.org/"+key,"relation":relation,"status":"registry-verified" if m else "unresolved","source":m["source"] if m else None}
        if m: record["registry_record"]=m
        a["evidence"].append(record)
        if m and not preview:
            n=work_node(m); a["identified_nodes"].append(n)
            (a["citation_nodes"] if key in explicit else a["mentioned_nodes"]).append(n)
    if a["own_record"]:
        a["evidence"].append({"target":"https://doi.org/"+a["doi"],"relation":"registered-publication-identity","status":"registry-verified","source":a["own_record"]["source"],"registry_record":a["own_record"]})
    for i,e in enumerate(a["extracted"]["equations"],1):
        a["evidence"].append({"relation":"mathematical-expression","position":i,**e})
    return [] if preview else [x["resource"] for x in hits]

def signature(a):
    """Content-sensitive visual grammar, explicitly decorative, not a plot."""
    seed=hashlib.sha256((a["id"]+"|"+a["type"]+"|"+"|".join(a["topics"])).encode()).digest()
    accent,muted=("#bce8c7","#53796f") if a["type"] in {"working-paper","technical-report","preprint","scientific-inquiry"} else ("#e8d1a3","#877452") if a["type"] in {"essay","fragment"} else ("#c2d4ff","#69799e")
    import math
    paths=[]
    if a["extracted"]["equations"]:
        # Equation-bearing works receive a field of intersecting trajectories.
        for i in range(22):
            pts=[]
            for j in range(121):
                x=j*8; t=x/960; y=20+i*14+45*math.sin(t*(5+seed[0]%7)+i*.25)*math.exp(-((t-.5)*2.8)**2)
                pts.append(f"{'M' if j==0 else 'L'}{x} {y:.2f}")
            paths.append(f'<path d="{" ".join(pts)}" fill="none" stroke="{accent if i%5==0 else muted}" stroke-width="{1.5 if i%5==0 else .8}"/>')
    elif a["type"]=="analysis":
        for i in range(32):
            x=30+i*29; h=30+seed[i]*.8
            paths.append(f'<rect x="{x}" y="{320-h:.2f}" width="16" height="{h:.2f}" fill="{accent if i%5==0 else muted}" opacity=".8"/>')
    else:
        for i in range(18):
            r=22+i*15; x=480+math.sin(i*.4+seed[1])*(30+seed[2]%60)
            paths.append(f'<ellipse cx="{x:.2f}" cy="180" rx="{r*1.4:.2f}" ry="{r*.65:.2f}" fill="none" stroke="{accent if i%4==0 else muted}" stroke-width="{1.4 if i%4==0 else .75}"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360"><rect width="960" height="360" fill="#161b21"/>'+''.join(paths)+'</svg>'

def cover_images(data,folder,ratios):
    from PIL import Image,ImageOps
    with Image.open(io.BytesIO(data)) as im:
        if im.width*im.height>40_000_000: raise ValueError("Cover image exceeds pixel budget")
        im=ImageOps.exif_transpose(im).convert("RGB")
        for name,w,h in ratios:
            # Preserve the entire figure without stretching/cropping scientific content.
            scaled=ImageOps.contain(im,(w,h),method=Image.Resampling.LANCZOS)
            canvas=Image.new("RGB",(w,h),"#161b21"); canvas.paste(scaled,((w-scaled.width)//2,(h-scaled.height)//2))
            target=folder/"images"/name; target.parent.mkdir(parents=True,exist_ok=True); canvas.save(target,format="PNG",optimize=True)
