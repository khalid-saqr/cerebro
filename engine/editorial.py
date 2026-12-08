"""Reviewed editorial metadata, separate from the immutable source manuscript."""
import json, re, html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/"data/editorial-seo.json").read_text())

def norm(s): return " ".join(s.casefold().split())

def apply(articles,preview):
    by_slug={a["slug"]:a for a in articles}
    groups=[]
    for row in DATA["collections"]:
        members=[] if preview else [by_slug[k] for k,v in DATA["articles"].items() if k in by_slug and v["collection"]==row["id"]]
        if members: groups.append({**row,"articles":members})
    for a in articles:
        e={} if preview or not a.get("origin") else DATA["articles"].get(a["slug"],{})
        a["seo_title"]=e.get("title",a["title"])
        a["seo_description"]=e.get("description",a["description"])
        a["editorial"]=e
        a["concepts"]=[]
        if not 1<=len(a["seo_title"])<=180 or not 1<=len(a["seo_description"])<=300: raise ValueError("Invalid search metadata")
    if not preview:
        for c in DATA["concepts"]:
            a=by_slug.get(c["slug"])
            if a is None or not a.get("origin"): continue
            # Verify both the name and evidentiary phrase against the original prose.
            body=norm(a["raw"].decode("utf-8-sig").split("---",2)[2])
            if norm(c["term"]) not in body or norm(c["evidence"]) not in body: raise ValueError("Concept evidence missing: "+c["term"])
            a["concepts"].append(c)
            if norm(c["term"]) not in {norm(t) for t in a["topics"]}: a["topics"].append(c["term"])
    return groups

def signature(a):
    """Original vector editorial illustrations, not data visualisation."""
    motif=a.get("editorial",{}).get("art")
    if not motif: return None
    import math
    p=[]
    def line(x1,y1,x2,y2,col="#82a99b",w=1,opacity=1):
        p.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{opacity}"/>')
    def circle(x,y,r,col="#cde8ae",fill="none",w=1):
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" stroke="{col}" fill="{fill}" stroke-width="{w}"/>')
    if motif=="jurisdiction":
        for i in range(19):
            y=35+i*16; line(72,y,420,180+(i-9)*5,"#729587",1,.7)
        p.append('<rect x="427" y="25" width="9" height="310" rx="4" fill="#d9e9b4"/>')
        for i in range(6):
            y=75+i*42; line(436,180,815,y,"#cde8ae",1.8,.9);circle(815,y,4,fill="#cde8ae")
        circle(431.5,180,39,"#d9e9b4",w=1.6)
    elif motif=="friction":
        for i in range(21):
            points=[]
            for j in range(121):
                x=40+j*7.33; t=j/120
                perturb=math.sin(t*48+i*.55)*math.sin(t*19+i*.3)*25*math.exp(-((t-.55)*4)**2)
                y=30+i*14+math.sin(t*5+i*.14)*9+perturb
                points.append(f'{"M" if not j else "L"}{x:.1f} {y:.1f}')
            p.append(f'<path d="{" ".join(points)}" stroke="{ "#d8e7aa" if i%5==0 else "#80a499"}" stroke-width="{1.6 if i%5==0 else .8}" fill="none"/>')
    elif motif=="audit":
        for i in range(16):
            y=50+i*17
            for j in range(3):
                x=90+j*270;line(x,y,x+200-(i*37+j*19)%75,y,"#81a29a",2,.6)
        p.append('<rect x="345" y="65" width="235" height="230" rx="14" fill="#18241f" fill-opacity=".86" stroke="#d6edab" stroke-width="2"/>')
        for i in range(9):line(368,90+i*22,554-(i*17)%55,90+i*22,"#d6edab",1.7,.9)
        circle(580,295,21,"#d6edab",w=3);line(595,310,645,342,"#d6edab",3)
    elif motif=="attrition":
        p.append('<rect x="100" y="40" width="540" height="280" rx="10" fill="none" stroke="#8aa59c" stroke-dasharray="6 6"/>')
        for i in range(9):
            y=60+i*29;circle(160,y,4,fill="#8aa59c")
            for j in range(2):
                yy=180+(i-4)*13+j*10;line(160,y,390,yy,"#829e93",1,.7);circle(390,yy,2.5)
                end=825 if (i+j)%3==0 else 600
                ey=45+(i*29+j*12)%270
                line(390,yy,end,ey,"#cde8ae" if end==825 else "#789a90",1.3,.8);circle(end,ey,4,fill="#cde8ae" if end==825 else "#789a90")
    elif motif=="trust":
        for x in (365,480,595):
            for j in range(10):circle(x,180,48+j*8,"#8aa59c" if j%3 else "#dce8b5",w=.8 if j%3 else 1.4)
        for x in (365,480,595):circle(x,180,8,fill="#dce8b5")
    elif motif=="translation":
        for i in range(8):
            for j in range(9):
                x=100+j*40;y=44+i*38
                if j<8:line(x,y,x+40,y,"#75968a",.8)
                if i<7:line(x,y,x,y+38,"#75968a",.8)
                circle(x,y,2,"#aac6aa",fill="#aac6aa")
        for i in range(8):
            y=44+i*38;line(420,y,600,180+(i-3.5)*13,"#cde8ae",1.2)
            for j in range(3):
                yy=30+(i*37+j*43)%300;line(600,180+(i-3.5)*13,850-j*33,yy,"#cde8ae",.85,.65);circle(850-j*33,yy,3,fill="#cde8ae")
    else: raise ValueError("Unknown editorial art motif")
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360"><rect width="960" height="360" fill="#161b21"/>'+''.join(p)+'</svg>'
