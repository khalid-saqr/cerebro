"""Verified source-preserving adapter for the first LaTeX Opinion preprint."""
import hashlib,re,subprocess,os,tempfile,calendar
from datetime import date
from pathlib import Path

def punctuation(s):
    return s.replace(chr(96)*2,"“").replace("''","”").replace("---","—").replace("--","–")

def format_text(s,plain=False):
    s=re.sub(r"\\textit\{([^{}]+)\}",lambda m:m[1] if plain else "*"+m[1]+"*",s)
    s=re.sub(r"\\url\{([^{}]+)\}",lambda m:m[1] if plain else "<"+m[1]+">",s)
    s=re.sub(r"\\href\{([^{}]+)\}\{([^{}]+)\}",lambda m:m[2] if plain else "["+m[2]+"]("+m[1]+")",s)
    return punctuation(s)

def convert(source):
    before,after=source.split(r"\end{abstract}")
    abstract=re.sub(r"\\noindent\s*","",before.split(r"\begin{abstract}")[1]).strip()
    body,bib=after.split(r"\begin{thebibliography}{99}")
    entries=[(m[1],m[2].strip()) for m in re.finditer(r"\\bibitem\{([^}]+)\}\s*([\s\S]*?)(?=\\bibitem\{|$)",bib.split(r"\end{thebibliography}")[0])]
    nums={k:i for i,(k,_) in enumerate(entries,1)}
    if len(nums)!=len(entries): raise ValueError("Duplicate LaTeX bibliography key")
    refs=[]
    for k,v in entries:
        u=re.search(r"\\(?:url|href)\{([^{}]+)\}",v)
        refs.append({"text":format_text(v,True),**({"url":u[1]} if u else {})})
    seen=set()
    def cite(m):
        keys=m[1].split(",");seen.update(keys)
        return r"\["+ ", ".join(f"[{nums[k]}](#reference-{nums[k]})" for k in keys)+r"\]"
    body=format_text(body.strip())
    body=re.sub(r"\\section\*\{([^{}]+)\}",r"## \1",body)
    body=re.sub(r"\\cite\{([^{}]+)\}",cite,body)
    if seen!=set(nums): raise ValueError("LaTeX cited and listed reference sets disagree")
    if re.search(r"\\[A-Za-z]+",body): raise ValueError("Untranslated source markup")
    body+="\n\n## References\n\n"+"\n\n".join(f"{i}. {format_text(v)}" for i,(_,v) in enumerate(entries,1))+"\n"
    title=re.search(r"\\title\{([^{}]+)\}",before)[1]
    return title,abstract,body,refs

def load(meta,body,folder,normalize,validate_text):
    m=meta["manuscript"]
    required={"genre","affiliation","email","orcid","source_sha256","bib_sha256","source_file","bib_file"}
    if not isinstance(m,dict) or set(m)!=required or m["genre"]!="Opinion" or meta["type"]!="preprint": raise ValueError("Invalid Opinion manuscript metadata")
    if m["source_file"]!="cacm_opinion_corrected.tex" or m["bib_file"]!="references.bib": raise ValueError("Unexpected source package names")
    if m["orcid"]!="0000-0002-3058-2705" or m["affiliation"]!=["College of Engineering and Technology","Arab Academy for Science, Technology and Maritime Transport","Alexandria 1029, Egypt"] or m["email"]!="k.saqr@aast.edu": raise ValueError("Manuscript author block mismatch")
    data={}
    for name,key in ((m["source_file"],"source_sha256"),(m["bib_file"],"bib_sha256")):
        p=folder/"source"/name
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(folder.resolve()): raise ValueError("Missing or unsafe source file")
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=m[key]: raise ValueError("Original source hash mismatch: "+name)
        data["source/"+name]=raw
    title,abstract,expected,refs=convert(data["source/"+m["source_file"]].decode("utf-8"))
    if title!=meta["title"] or abstract!=meta["abstract"] or expected.strip()!=body.strip() or normalize(refs,validate_text)!=meta["references"]:
        raise ValueError("Markdown conversion diverges from original LaTeX source")
    return data

def anchor_references(html,count):
    pattern=r'(<h2 id="references">References</h2>\s*<ol[^>]*>)([\s\S]*?)(</ol>)'
    n=0
    def anchor(m):
        nonlocal n
        def item(x):
            nonlocal n
            n+=1
            return f'<li id="reference-{n}">'
        return m[1]+re.sub(r"<li>",item,m[2])+m[3]
    html=re.sub(pattern,anchor,html,count=1)
    if n!=count: raise ValueError(f"Expected {count} reference anchors, generated {n}")
    return html

def original_pdf(a,folder):
    # Compile only the exact inspected, approved source, with shell escape disabled.
    if a["manuscript"]["source_sha256"]!="40f883da06d891c78f4734c8fa75ff410f41e49ccc4d8a68efb6cbc2bd8c6750":
        raise ValueError("Original LaTeX compiler is restricted to this inspected source")
    import pikepdf
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for p,b in a["source_files"].items(): (d/Path(p).name).write_bytes(b)
        name=a["manuscript"]["source_file"]
        env={**os.environ,"SOURCE_DATE_EPOCH":str(calendar.timegm(date.fromisoformat(a["date"]).timetuple())),"FORCE_SOURCE_DATE":"1","openout_any":"p"}
        for _ in range(2):
            subprocess.run(["pdflatex","-no-shell-escape","-interaction=nonstopmode","-halt-on-error",name],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True,timeout=90)
        raw=d/Path(name).with_suffix(".pdf")
        log=(d/Path(name).with_suffix(".log")).read_text(errors="replace")
        if "undefined citations" in log or "undefined references" in log: raise ValueError("Original LaTeX compilation has unresolved references")
        with pikepdf.open(raw) as pdf:
            pdf.docinfo["/Title"]=a["title"]
            pdf.docinfo["/Author"]=a["author_name"]
            pdf.docinfo["/Subject"]="Author's original LaTeX typesetting — Opinion preprint"
            pdf.Root["/Lang"]=a["language"]
            pdf.save(folder/"article-original.pdf",deterministic_id=True)
