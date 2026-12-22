"""Pass 2: deterministic bibliographic, semantic and discovery artifacts.

No remote inference, DOI minting or author-text rewriting. Topic matches are
navigation aids, not assertions of scientific validation or source citation.
"""
from __future__ import annotations
import base64
from collections import defaultdict
from datetime import date
from email.utils import formatdate
import calendar
import hashlib
import html
import io
import json
import mimetypes
import os
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

try:
    from . import enrichment as enrich, editorial
except ImportError:
    import enrichment as enrich
    import editorial

SCHOLARLY={"working-paper","technical-report","preprint"}
DOI_RE=re.compile(r"10\.\d{4,9}/[^\s<>\"{}]+",re.I)
PREVIEW_BASE="https://example.invalid/cerebro/"
PREVIEW_PERSON={"@id":PREVIEW_BASE+"#fixture-author","@type":"Person","name":"Editorial test fixture"}
RATIOS=[("square.png",1200,1200),("standard.png",1200,900),("wide.png",1200,675)]
ROOT=Path(__file__).resolve().parents[1]

def dump(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n"

def json_script(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026").replace("\u2028","\\u2028").replace("\u2029","\\u2029")

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data,encoding="utf-8",newline="\n")

def doi(value):
    if not isinstance(value,str): raise ValueError("DOI must be a string")
    value=re.sub(r"^https://(?:dx\.)?doi\.org/|^doi:\s*","",value.strip(),flags=re.I)
    if not DOI_RE.fullmatch(value): raise ValueError("Invalid DOI syntax: "+value)
    return value.lower()

def https_url(value):
    if not isinstance(value,str) or any(ord(c)<33 for c in value) or "\\" in value:
        raise ValueError("Reference URL must be an absolute HTTP(S) URL")
    u=urlsplit(value)
    if u.scheme not in {"https","http"} or not u.hostname or u.username or u.password:
        raise ValueError("Reference URL must be an absolute HTTP(S) URL")
    return value

def normalize_references(value,validate_text):
    if not isinstance(value,list) or len(value)>250: raise ValueError("references must be a list of at most 250 records")
    out=[]; seen=set()
    for r in value:
        if not isinstance(r,dict) or set(r)-{"text","doi","url"} or "text" not in r:
            raise ValueError("Reference requires text, optional doi or url")
        entry={"text":validate_text(r["text"],"reference text",2000)}
        if "doi" in r:
            entry["doi"]=doi(r["doi"]); entry["url"]="https://doi.org/"+entry["doi"]
        if "url" in r:
            u=https_url(r["url"])
            if "doi" in entry and u.lower()!=entry["url"]: raise ValueError("Conflicting DOI and URL")
            entry["url"]=u
            if urlsplit(u).hostname in {"doi.org","dx.doi.org"}:
                entry["doi"]=doi(unquote(urlsplit(u).path.lstrip("/")))
                entry["url"]="https://doi.org/"+entry["doi"]
        key=entry.get("doi",entry.get("url",entry["text"].casefold()))
        if key in seen: raise ValueError("Repeated reference: "+key)
        seen.add(key); out.append(entry)
    return out

def term_key(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split())

def term_code(value):
    return hashlib.sha256(term_key(value).encode()).hexdigest()[:20]

def ref(id):
    return {"@id":id}

def registry(config,preview):
    obj=json.loads((ROOT/"data/semantic-registry.json").read_text())
    if obj["author"]["@id"]!=config["author"]["id"] or config["author"]["orcid"] not in obj["author"]["sameAs"]:
        raise ValueError("Author identity is inconsistent with reviewed registry")
    return obj

def build_context(config,articles,preview):
    reg=registry(config,preview)
    base=PREVIEW_BASE if preview else config["base_url"]
    author=PREVIEW_PERSON.copy() if preview else reg["author"]
    site_id=base+"#website"; terms_id=base+"#subjects"
    site={"@id":site_id,"@type":"WebSite","name":"Cerebro — Thinking in public","url":base,"description":"An independent intellectual publication."}
    if not preview: site["author"]=ref(author["@id"])
    termset={"@id":terms_id,"@type":"DefinedTermSet","name":"Cerebro subject index","url":base+"topics/"}
    collections=editorial.apply(articles,preview)
    terms={}
    concept_definitions={term_key(c["term"]):c for a in articles for c in a["concepts"]}
    by_topic=defaultdict(list)
    for a in articles:
        a["semantic_url"]=base+"articles/"+a["slug"]+"/"
        a["entity_id"]=a["semantic_url"]+"#article"
        a["scholarly"]=a["type"] in SCHOLARLY
        a["topic_keys"]=[term_key(t) for t in a["topics"]]
        for t,k in zip(a["topics"],a["topic_keys"]):
            if k not in terms:
                terms[k]={"@id":base+"topics/#term-"+term_code(t),"@type":"DefinedTerm","name":t,"termCode":term_code(t),"inDefinedTermSet":ref(terms_id),"url":base+"topics/#term-"+term_code(t)}
            if k in concept_definitions: terms[k]["description"]=concept_definitions[k]["definition"]
            by_topic[k].append(a)
        a["author_name"]=author["name"]
    termset["hasDefinedTerm"]=[ref(t["@id"]) for _,t in sorted(terms.items())]
    resources={}
    for a in articles:
        a["topic_records"]=[{"name":terms[k]["name"],"anchor":"term-"+terms[k]["termCode"],"id":terms[k]["@id"]} for k in a["topic_keys"]]
        a["external_context"]=enrich.enrich(a,reg,preview)
        for n in a["external_context"]+a["identified_nodes"]: resources[n["@id"]]=n
        a["image_alt"]=a["cover"]["alt"] if a.get("cover") else a["editorial"].get("alt","Decorative editorial composition for "+a["title"])
        for c in a["concepts"]:
            a["evidence"].append({"target":terms[term_key(c["term"])]["@id"],"relation":"concept-discussed","source":a["origin"]["url"],"evidence":c["evidence"],"interpretation":c["definition"]})
        a["layout"]="mathematical" if a["extracted"]["equations"] else "analysis" if a["type"]=="analysis" else "essay"
        related=[]
        for b in articles:
            if b is a: continue
            common=set(a["topic_keys"]) & set(b["topic_keys"])
            if common: related.append((len(common),b,sorted(terms[k]["name"] for k in common)))
        related.sort(key=lambda r:(-r[0],r[1]["slug"]))
        a["related_articles"]=[{"slug":b["slug"],"title":b["title"],"url":b["semantic_url"],"topics":common} for _,b,common in related[:6]]
        a["image_urls"]=[a["semantic_url"]+"images/"+name for name,_,_ in RATIOS]
        a["social_url"]=a["semantic_url"]+"images/social.png"
        a["pdf_url"]=a["semantic_url"]+"article.pdf" if a["scholarly"] else None
        cited=[]
        for r in a["references"]:
            # Author-supplied reference text is authoritative, not an external assertion.
            cited.append(r["text"]+(" "+r["url"] if "url" in r and r["url"] not in r["text"] else ""))
        work={"@id":a["entity_id"],"@type":"ScholarlyArticle" if a["scholarly"] else "BlogPosting","headline":a["title"],"name":a["title"],"description":a["seo_description"],"url":a["semantic_url"],"identifier":a["id"],"version":str(a["revision"]),"datePublished":a["date"],"dateModified":a["modified"],"inLanguage":a["language"],"author":ref(author["@id"]),"mainEntityOfPage":ref(a["semantic_url"]+"#page"),"isPartOf":ref(site_id),"image":a["image_urls"],"keywords":a["topics"],"about":[ref(terms[k]["@id"]) for k in a["topic_keys"]],"isAccessibleForFree":True,"genre":a["type"]}
        if a.get("abstract"): work["abstract"]=a["abstract"]
        if a.get("manuscript"): work["genre"]="Opinion preprint"
        if a.get("origin") and not preview: work["isBasedOn"]=a["origin"]["url"]
        if cited: work["citation"]=cited+[ref(n["@id"]) for n in a["citation_nodes"]]
        if a["mentioned_nodes"]: work["mentions"]=[ref(n["@id"]) for n in a["mentioned_nodes"]]
        if a["own_record"]: work["sameAs"]="https://doi.org/"+a["doi"]
        if a["scholarly"]:
            work["encoding"]={"@type":"MediaObject","contentUrl":a["pdf_url"],"encodingFormat":"application/pdf"}
        page={"@id":a["semantic_url"]+"#page","@type":"WebPage","url":a["semantic_url"],"name":a["title"],"description":a["seo_description"],"inLanguage":a["language"],"isPartOf":ref(site_id),"mainEntity":ref(a["entity_id"])}
        links=[n["url"] for n in a["external_context"]]+[b["url"] for b in a["related_articles"]]
        if links: page["relatedLink"]=links
        if a["external_context"]: page["mentions"]=[ref(n["@id"]) for n in a["external_context"]]
        a["work_node"]=work; a["page_node"]=page
        # Local graph has complete reference closure but does not clone unrelated articles.
        scoped_set={k:v for k,v in termset.items() if k!="hasDefinedTerm"}
        nodes=[page,work,site,author,scoped_set,*[terms[k] for k in a["topic_keys"]],*a["external_context"],*a["identified_nodes"]]
        a["graph"]={"@context":"https://schema.org","@graph":nodes}
    home={"@id":base+"#page","@type":"CollectionPage","name":"Cerebro — Thinking in public","url":base,"isPartOf":ref(site_id),"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":a["semantic_url"],"name":a["title"]} for i,a in enumerate(articles)]}}
    scholarly={"@id":base+"scholarly/#page","@type":"CollectionPage","name":"Cerebro scholarly publications","url":base+"scholarly/","isPartOf":ref(site_id),"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":a["semantic_url"],"name":a["title"]} for i,a in enumerate(a for a in articles if a["scholarly"])]}}
    topicpage={"@id":base+"topics/#page","@type":"CollectionPage","name":"Cerebro subject index","url":base+"topics/","isPartOf":ref(site_id),"mainEntity":ref(terms_id)}
    bridgepage={"@id":base+"connections/#page","@type":"CollectionPage","name":"Cerebro connected research","url":base+"connections/","isPartOf":ref(site_id)}
    bridge_rows={}
    if not preview:
        for m in reg["mappings"]:
            for n in m["resources"]:
                bridge_rows.setdefault(n["@id"],{"resource":n,"anchor":"resource-"+hashlib.sha256(n["@id"].encode()).hexdigest()[:20],"articles":[]})
        for a in articles:
            for n in a["external_context"]: bridge_rows[n["@id"]]["articles"].append(a)
    global_nodes=[site,author,home,scholarly,topicpage,bridgepage,termset,*terms.values(),*resources.values()]
    for a in articles: global_nodes.extend([a["page_node"],a["work_node"]])
    global_graph={"@context":"https://schema.org","@graph":global_nodes}
    topic_index=[{"name":t["name"],"anchor":"term-"+t["termCode"],"articles":by_topic[k],"definition":t.get("description"),"source":concept_definitions.get(k)} for k,t in sorted(terms.items())]
    for g in [global_graph,*[a["graph"] for a in articles]]:
        check_graph(g)
    return {"base":base,"author":author,"graph":global_graph,"bridges":sorted(bridge_rows.values(),key=lambda r:r["resource"]["name"]),"bridge_graph":{"@context":"https://schema.org","@graph":[site,author,bridgepage]},"topics":topic_index,"collections":collections,"home_graph":{"@context":"https://schema.org","@graph":[site,author,home]},"scholarly_graph":{"@context":"https://schema.org","@graph":[site,author,scholarly]},"topics_graph":{"@context":"https://schema.org","@graph":[site,author,topicpage,termset,*terms.values()]}}

def check_graph(graph):
    nodes=graph["@graph"]; ids={n["@id"] for n in nodes}
    if len(ids)!=len(nodes): raise ValueError("Duplicate semantic entity")
    def walk(v):
        if isinstance(v,dict):
            if set(v)=={"@id"} and v["@id"] not in ids: raise ValueError("Unresolved semantic entity: "+v["@id"])
            for x in v.values(): walk(x)
        elif isinstance(v,list):
            for x in v: walk(x)
    walk(nodes)

def raster(svg,path,w,h):
    svg=svg.replace("<svg ","<svg preserveAspectRatio=\"xMidYMid slice\" ",1)
    # Explicit root dimensions and viewBox ensure a consistent crop at each aspect ratio.
    svg=svg.replace("<svg ","<svg width=\""+str(w)+"\" height=\""+str(h)+"\" ",1)
    p=subprocess.run(["rsvg-convert","--format=png","--width",str(w),"--height",str(h)],input=svg.encode(),capture_output=True,check=True)
    if p.stdout[:8]!=b"\x89PNG\r\n\x1a\n" or int.from_bytes(p.stdout[16:20],"big")!=w or int.from_bytes(p.stdout[20:24],"big")!=h: raise ValueError("Incorrect social image dimensions")
    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(p.stdout)

def images(svg,folder):
    for name,w,h in RATIOS+[("social.png",1200,630)]:
        raster(svg,folder/"images"/name,w,h)

def bib_escape(s):
    replacements={"\\":r"\textbackslash{}","{":r"\{","}":r"\}","&":r"\&","%":r"\%","#":r"\#","_":r"\_","$":r"\$","^":r"\textasciicircum{}","~":r"\textasciitilde{}"}
    return "".join(replacements.get(c,c) for c in s)

def exports(a,folder,preview):
    author="Editorial test fixture" if preview else "Saqr, Khalid"
    key="cerebro-"+a["id"]
    fields={"title":a["title"],"author":author,"year":a["date"][:4],"howpublished":"Cerebro — Thinking in public","url":a["semantic_url"],"note":f'{a["type"]}; revision {a["revision"]}; record {a["id"]}'}
    if a.get("abstract"): fields["abstract"]=a["abstract"]
    if a["own_record"]: fields["doi"]=a["doi"]
    if a.get("origin"): fields["note"]+="; originally published on Medium "+a["origin"]["published_at"][:10]+"; "+a["origin"]["url"]
    bib="@misc{"+key+",\n"+",\n".join("  "+k+" = {"+bib_escape(str(v))+"}" for k,v in fields.items())+"\n}\n"
    write(folder/"citation.bib",bib)
    ris_type="RPRT" if a["type"] in {"working-paper","technical-report"} else "UNPB" if a["type"]=="preprint" else "GEN"
    fields=[("TY",ris_type),("TI",a["title"]),("AU",author),("PY",a["date"][:4]),("DA",a["date"].replace("-","/")),("PB","Cerebro — Thinking in public"),("UR",a["semantic_url"]),("ID",a["id"]),("LA",a["language"]),("N1",f'Revision {a["revision"]}; {a["type"]}')]
    if a.get("abstract"): fields.append(("AB",a["abstract"]))
    if a["own_record"]: fields.append(("DO",a["doi"]))
    if a.get("origin"): fields.append(("N1","Original Medium publication: "+a["origin"]["url"]))
    fields.extend(("KW",t) for t in a["topics"])
    write(folder/"citation.ris","".join(f"{k}  - {v}\n" for k,v in fields)+"ER  - \n")
    # Preserve source bytes, including original line endings, without editorial modification.
    (folder/"article.md").write_bytes(a["raw"])
    write(folder/"article.jsonld",dump(a["graph"]))
    record={k:a[k] for k in ("id","title","type","date","modified","revision","language","description","topics","fingerprint","references")}
    record.update(url=a["semantic_url"],entity_id=a["entity_id"],author=a["author_name"],pdf=a["pdf_url"],preview=preview)
    if a["own_record"]: record["doi"]=a["doi"]
    if a.get("origin"): record["origin"]=a["origin"]
    if a.get("manuscript"): record["manuscript"]=a["manuscript"] | {"original_pdf":a["semantic_url"]+"article-original.pdf","peer_review":"not asserted","bibliography_authority":"thebibliography in the original LaTeX; accompanying BibTeX file retained as supplied"}
    record["semantic_evidence"]="semantic-evidence.json"
    record["image_alt"]=a["image_alt"]
    record["seo"]={"title":a["seo_title"],"description":a["seo_description"],"reviewed":bool(a["editorial"]),"collection":a["editorial"].get("collection"),"artwork":a["editorial"].get("art")}
    if a["editorial"]: record["editorial_review"]={"scope":a["editorial"]["review"],"sources":a["editorial"]["sources"],"status":"partial-source-review"}
    write(folder/"semantic-evidence.json",dump({"article":a["entity_id"],"relations":a["evidence"],"policy":"Literal mentions and declared topics are contextual; only author-declared references assert citations. Registry verification verifies identity, not evidentiary validity."}))
    write(folder/"record.json",dump(record))

def pdf_html(env,a,preview):
    def inline_image(m):
        target=html.unescape(m[1]); key=unquote(target)
        if key not in a["images"]: raise ValueError("PDF image not found: "+key)
        mime=mimetypes.guess_type(key)[0]
        return 'src="data:'+mime+';base64,'+base64.b64encode(a["images"][key]).decode()+'"'
    body=re.sub(r'src="([^"]+)"',inline_image,str(a["html"]))
    from markupsafe import Markup
    return env.get_template("paper.html").render(a=a,body=Markup(body),preview=preview)

def pdfs(env,articles,stage,preview):
    scholarly=[a for a in articles if a["scholarly"]]
    if not scholarly: return
    import pikepdf
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        kwargs={"executable_path":os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
        browser=p.chromium.launch(**kwargs)
        try:
            for a in scholarly:
                page=browser.new_page(java_script_enabled=False,locale=a["language"],color_scheme="light")
                page.route("**/*",lambda r:r.abort())
                page.set_content(pdf_html(env,a,preview),wait_until="load")
                page.emulate_media(media="print")
                if not page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"): raise ValueError("PDF figure failed to load")
                raw=page.pdf(format="A4",print_background=True,prefer_css_page_size=True,tagged=True,outline=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="width:100%;text-align:center;font-size:9px;color:#4d5752;font-family:Arial">Cerebro · <span class="pageNumber"></span> / <span class="totalPages"></span></div>')
                page.close()
                path=stage/"articles"/a["slug"]/"article.pdf"
                with pikepdf.open(io.BytesIO(raw)) as doc:
                    info=doc.docinfo
                    for k in list(info.keys()): del info[k]
                    if "/Metadata" in doc.Root: del doc.Root["/Metadata"]
                    if "/StructTreeRoot" not in doc.Root: raise ValueError("Scholarly PDF lacks structure tags")
                    doc.Root["/Lang"]=a["language"]
                    info["/Title"]=a["title"]; info["/Author"]=a["author_name"]; info["/Subject"]=a["type"]+" — Cerebro"
                    info["/Keywords"]=", ".join(a["topics"])
                    info["/CreationDate"]="D:"+a["date"].replace("-","")+"000000Z"
                    info["/ModDate"]="D:"+a["modified"].replace("-","")+"000000Z"
                    doc.save(path,deterministic_id=True)
                if not path.is_file() or path.stat().st_size>5_000_000: raise ValueError("Scholarly PDF exceeds 5 MB or is missing")
                txt=subprocess.run(["pdftotext",str(path),"-"],capture_output=True,text=True,check=True).stdout
                if len(txt.strip())<60: raise ValueError("Scholarly PDF has no extractable full text")
                if a["language"]=="en" and " ".join(a["title"].split()) not in " ".join(txt.split()): raise ValueError("Scholarly PDF title is not extractable")
        finally: browser.close()

def rss_date(value):
    return formatdate(calendar.timegm(date.fromisoformat(value).timetuple()),usegmt=True)

def discovery(stage,config,articles,context,preview):
    base=context["base"]
    write(stage/"knowledge-graph.jsonld",dump(context["graph"]))
    index=[{k:a[k] for k in ("id","title","type","date","modified","revision","language","description","topics","fingerprint")} | {"url":a["semantic_url"],"entity_id":a["entity_id"],"pdf":a["pdf_url"]} for a in articles]
    write(stage/"publications.json",dump({"preview":preview,"articles":index}))
    # Reciprocal discovery: stable, source-specific article listings; no cloned prose.
    bridge={}
    for a in articles:
        for n in a["external_context"]:
            bridge.setdefault(n["@id"],[]).append({"title":a["title"],"url":a["semantic_url"],"entity_id":a["entity_id"],"date":a["date"]})
    write(stage/"connections.json",dump({"preview":preview,"source":"Cerebro","resources":bridge}))
    # RSS is a concise article discovery feed; no synthetic authorship.
    rss=ET.Element("rss",version="2.0"); chan=ET.SubElement(rss,"channel")
    for k,v in {"title":"Cerebro — Thinking in public"+(" (test preview)" if preview else ""),"link":base,"description":"Independent intellectual publication."}.items(): ET.SubElement(chan,k).text=v
    if articles:
        ET.SubElement(chan,"lastBuildDate").text=rss_date(max(a["modified"] for a in articles))
    if not preview and config["release_enabled"]:
        ET.register_namespace("atom","http://www.w3.org/2005/Atom")
        ET.SubElement(chan,"{http://www.w3.org/2005/Atom}link",rel="self",type="application/rss+xml",href=base+"feed.xml")
        ET.SubElement(chan,"{http://www.w3.org/2005/Atom}link",rel="hub",href="https://pubsubhubbub.appspot.com/")
    for a in articles:
        item=ET.SubElement(chan,"item")
        for k,v in {"title":a["title"],"link":a["semantic_url"],"description":a["description"],"pubDate":rss_date(a["date"])}.items(): ET.SubElement(item,k).text=v
        ET.SubElement(item,"guid",isPermaLink="true").text=a["semantic_url"]
        for t in a["topics"]: ET.SubElement(item,"category").text=t
    write(stage/"feed.xml",ET.tostring(rss,encoding="unicode",xml_declaration=True)+"\n")
    sm=ET.Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    # Qualification previews may never advertise production fixture URLs.
    # Until the release gate is opened, the prospective production sitemap is empty.
    entries=[]
    if preview or config["release_enabled"]:
        entries=[(base,None),(base+"topics/",None),(base+"connections/",None)]+([(base+"scholarly/",None)] if preview or any(a["scholarly"] for a in articles) else [])+[(a["semantic_url"],a["modified"]) for a in articles]
    for u,d in entries:
        item=ET.SubElement(sm,"url"); ET.SubElement(item,"loc").text=u
        if d: ET.SubElement(item,"lastmod").text=d
    write(stage/"sitemap.xml",ET.tostring(sm,encoding="unicode",xml_declaration=True)+"\n")
    # Separate image sitemap: canonical article URLs and actual local images only.
    image_ns="http://www.google.com/schemas/sitemap-image/1.1"
    ET.register_namespace("image",image_ns)
    ims=ET.Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    if not preview and config["release_enabled"]:
        for a in articles:
            item=ET.SubElement(ims,"url")
            ET.SubElement(item,"loc").text=a["semantic_url"]
            paths=sorted(a["images"]) if a["images"] else ["signature.svg"]
            for path in paths:
                assert (stage/"articles"/a["slug"]/path).is_file(), path
                image=ET.SubElement(item,"{"+image_ns+"}image")
                ET.SubElement(image,"{"+image_ns+"}loc").text=a["semantic_url"]+quote(path,safe="/")
    write(stage/"sitemap-images.xml",ET.tostring(ims,encoding="unicode",xml_declaration=True)+"\n")
    # At a project Pages path, this file is informational; host-root robots governs crawling.
    enabled=not preview and config["release_enabled"]
    write(stage/"robots.txt",("User-agent: *\nAllow: /\nSitemap: "+base+"sitemap.xml\nSitemap: "+base+"sitemap-images.xml\n") if enabled else "User-agent: *\nDisallow: /\n# Nonpublic build.\n")
    if not enabled:
        write(stage/"llms.txt","# Cerebro — nonpublic build\n\nNo public articles advertised.\n")
        return
    lines=["# Cerebro — Thinking in public","","> Independent intellectual publication by "+context["author"]["name"]+"; essays, scientific inquiries and scholarly manuscripts. The canonical HTML pages are the authoritative reading versions. The publication records identify editions and sources; no peer review is implied.","","## Discovery",
           "- [Publication index]("+base+")","- [Subject index]("+base+"topics/)",
           "- [Scholarly publications]("+base+"scholarly/)","- [Author and ORCID]("+config["author"]["url"]+")",
           "- [Knowledge graph]("+base+"knowledge-graph.jsonld)","- [Connected research]("+base+"connections/)",
           "- [Publication records]("+base+"publications.json)","- [RSS]("+base+"feed.xml)",
           "- [Canonical HTML sitemap]("+base+"sitemap.xml)","- [Image sitemap]("+base+"sitemap-images.xml)","","## Articles"]
    for a in articles:
        lines.append("- ["+a["title"]+"]("+a["semantic_url"]+"): "+a["description"])
        lines.append("  - [Original Markdown]("+a["semantic_url"]+"article.md) · [Article JSON-LD]("+a["semantic_url"]+"article.jsonld) · [Edition record]("+a["semantic_url"]+"record.json)")
        if a["pdf_url"]:
            lines.append("  - [Scholarly PDF]("+a["pdf_url"]+")")
    write(stage/"llms.txt","\n".join(lines)+"\n")
