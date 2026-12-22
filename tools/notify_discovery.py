"""Notify search discovery services only after successful live Pages verification."""
import argparse
import json
import re
import subprocess
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = "https://khalid-saqr.github.io/cerebro/"
HOST = "khalid-saqr.github.io"
# Existing public verification file at host root (not a secret/API credential).
KEY = "khalidsaqr5c79e2b813a64d9fb7e03a12"
KEY_URL = "https://" + HOST + "/" + KEY + ".txt"
HUB = "https://pubsubhubbub.appspot.com/"
SM = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def canonical_urls(data):
    urls = [node.text for node in ET.fromstring(data).findall(SM+"url/"+SM+"loc")]
    if not urls or len(urls) != len(set(urls)):
        raise ValueError("Empty or duplicate canonical sitemap")
    for url in urls:
        u = urllib.parse.urlsplit(url)
        if not url.startswith(BASE) or not url.endswith("/") or u.query or u.fragment or ".." in u.path.split("/"):
            raise ValueError("Non-Cerebro canonical URL: "+str(url))
    return urls


def select_urls(urls, changed):
    # Unknown base/manual request or site-wide output change: submit full sitemap.
    if changed is None or any(p.startswith(("engine/", "templates/", "assets/", "data/")) or p == "site.json" for p in changed):
        return urls
    slugs = {p.split("/")[1] for p in changed if p.startswith("articles/") and len(p.split("/")) >= 3}
    if not slugs:
        return []
    return [url for url in urls if url in {BASE, BASE+"topics/", BASE+"connections/", BASE+"scholarly/"} or any(url == BASE+"articles/"+s+"/" for s in slugs)]


def changes(before):
    if not before or not re.fullmatch(r"[0-9a-f]{40}", before) or before == "0"*40:
        return None
    result = subprocess.run(["git","diff","--name-only",before,"HEAD","--"],capture_output=True,text=True)
    return result.stdout.splitlines() if result.returncode == 0 else None


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Cerebro discovery verification","Cache-Control":"no-cache"}), timeout=30) as r:
        if r.status != 200 or r.url != url:
            raise ValueError("Unexpected live discovery response: "+url)
        return r.read()


def post(url, body, content_type):
    req=urllib.request.Request(url,data=body,headers={"Content-Type":content_type,"User-Agent":"Cerebro discovery notification"},method="POST")
    with urllib.request.urlopen(req,timeout=30) as r:
        return r.status


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("channel",choices=["indexnow","websub"])
    p.add_argument("root",type=Path)
    p.add_argument("--before")
    args=p.parse_args()
    catalog=json.loads((args.root/"publications.json").read_text())
    if catalog["preview"]:
        raise SystemExit("Never notify discovery services for preview builds")
    sitemap=(args.root/"sitemap.xml").read_bytes()
    if get(BASE+"sitemap.xml") != sitemap:
        raise SystemExit("Live sitemap differs from qualified artifact; no notification")
    urls=select_urls(canonical_urls(sitemap),changes(args.before))
    if not urls:
        print("No canonical content changes; skipped.")
        return
    if args.channel=="indexnow":
        if get(KEY_URL).decode().strip()!=KEY:
            raise SystemExit("Host verification key differs; no notification")
        payload={"host":HOST,"key":KEY,"keyLocation":KEY_URL,"urlList":urls}
        status=post("https://api.indexnow.org/indexnow",json.dumps(payload).encode(),"application/json; charset=utf-8")
        if status not in (200,202):
            raise SystemExit("Unexpected IndexNow response: "+str(status))
        print(f"IndexNow HTTP {status}: {len(urls)} canonical URLs submitted; receipt is not indexing.")
    else:
        if get(BASE+"feed.xml") != (args.root/"feed.xml").read_bytes():
            raise SystemExit("Live feed differs from qualified artifact; no notification")
        status=post(HUB,urllib.parse.urlencode({"hub.mode":"publish","hub.url":BASE+"feed.xml"}).encode(),"application/x-www-form-urlencoded")
        if not 200<=status<300:
            raise SystemExit("Unexpected WebSub response: "+str(status))
        print(f"WebSub HTTP {status}: feed update submitted; delivery and indexing are not guaranteed.")


if __name__=="__main__":
    main()
