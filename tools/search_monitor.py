"""Private, opt-in Search Console monitoring. Requires authorised local credentials."""
import argparse,json,os,csv
from pathlib import Path
from urllib.parse import quote
BASE="https://khalid-saqr.github.io/cerebro/"
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--start",required=True);p.add_argument("--end",required=True);p.add_argument("--output",required=True);p.add_argument("--submit",action="store_true");a=p.parse_args()
    from datetime import date
    assert date.fromisoformat(a.start)<=date.fromisoformat(a.end)
    out=Path(a.output).expanduser().resolve();root=Path(__file__).resolve().parents[1]
    if out==root or root in out.parents: p.error("Output must be outside public repository")
    secret=os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if not secret:p.error("Set GSC_SERVICE_ACCOUNT_JSON locally; never commit credentials")
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    prop=os.environ.get("GSC_SITE_URL","https://khalid-saqr.github.io/")
    scope="https://www.googleapis.com/auth/webmasters"+("" if a.submit else ".readonly")
    c=service_account.Credentials.from_service_account_info(json.loads(secret),scopes=[scope])
    api="https://www.googleapis.com/webmasters/v3/sites/"+quote(prop,safe="")
    out.mkdir(parents=True,exist_ok=True)
    with AuthorizedSession(c) as s:
        if a.submit:
            from urllib.request import urlopen
            with urlopen(BASE+"sitemap.xml",timeout=30) as response:
                assert response.status==200
            s.put(api+"/sitemaps/"+quote(BASE+"sitemap.xml",safe=""),timeout=30).raise_for_status()
        for dimensions in (["page"],["page","query"]):
            fields=dimensions+["clicks","impressions","ctr","position"]
            with (out/("cerebro-"+"-".join(dimensions)+"-"+a.start+"-"+a.end+".csv")).open("w",newline="",encoding="utf-8") as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();start=0
                while True:
                    body={"startDate":a.start,"endDate":a.end,"dimensions":dimensions,"type":"web","dataState":"final","rowLimit":25000,"startRow":start,"dimensionFilterGroups":[{"filters":[{"dimension":"page","operator":"contains","expression":BASE}]}]}
                    r=s.post(api+"/searchAnalytics/query",json=body,timeout=60);r.raise_for_status();rows=r.json().get("rows",[])
                    for row in rows:
                        if row["keys"][0].startswith(BASE):writer.writerow(dict(zip(dimensions,row["keys"]))|{k:row[k] for k in fields[len(dimensions):]})
                    if len(rows)<25000:break
                    start+=len(rows)
    print("Private Search Console reports exported; anonymised/low-volume queries may be omitted.")
if __name__=="__main__":main()
