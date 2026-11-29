import json,re
from datetime import datetime,timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
URL="https://oehb-handball.liga.nu/cgi-bin/WebObjects/nuLigaHBAT.woa/wa/groupPage?displayTyp=vorrunde&displayDetail=meetings&championship=N%C3%96HV+26%2F27&group=218680"
def main():
 r=requests.get(URL,headers={"User-Agent":"Mozilla/5.0 HandballDashboard/1.0"},timeout=30);r.raise_for_status()
 s=BeautifulSoup(r.text,"html.parser");ts=s.find_all("table")
 if len(ts)<2:
  print("DEBUG_URL",r.url,"STATUS",r.status_code,"TITLE",s.title.get_text(" ",strip=True) if s.title else "none","TABLES",len(ts))
  print("DEBUG_BODY",s.get_text(" ",strip=True)[:5000])
  raise RuntimeError("nuLiga meetings page has no expected tables")
 standings=[]
 for tr in ts[0].find_all("tr"):
  c=[x.get_text(" ",strip=True) for x in tr.find_all(["th","td"],recursive=False)]
  # nuLiga includes an empty first cell before the rank column.
  off=1 if c and c[0]=="" else 0
  if len(c)>=off+9 and c[off].isdigit() and ":" in c[off+6]:
   v=c[off:off+9]
   standings.append(dict(rank=int(v[0]),team=v[1],matches=v[2],wins=v[3],draws=v[4],losses=v[5],goals=v[6],diff=v[7],points=v[8]))
 # Hypo NÖ 3 participates außer Konkurrenz and is intentionally not ranked by nuLiga.
 if not any("Hypo NÖ 3" in x["team"] for x in standings):
  standings.append(dict(rank="–",team="Hypo NÖ 3 (a.K.)",matches="–",wins="–",draws="–",losses="–",goals="–",diff="–",points="a.K."))
 if not any("Gänserndorf" in x["team"] for x in standings):raise RuntimeError("Standings validation failed")
 fixtures=[];day=""
 for tr in ts[1].find_all("tr"):
  c=[x.get_text(" ",strip=True).replace("\xa0"," ") for x in tr.find_all(["th","td"],recursive=False)]
  if len(c)<8:continue
  if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}",c[1] or ""):day=c[1]
  time=c[2]
  if not re.fullmatch(r"\d{2}:\d{2}",time or ""):continue
  home,away,score=c[5],c[6],c[7]
  if not home or not away or home in ("Heimverein","Gastverein"):continue
  if not re.fullmatch(r"\d+:\d+",score or "") or score=="0:0":score=""
  fixtures.append(dict(date=day,time=time,home=home,away=away,score=score))
 if not fixtures:raise RuntimeError("Fixture parsing failed")
 Path("data.json").write_text(json.dumps(dict(source=URL,fetched_at=datetime.now(timezone.utc).isoformat(),standings=standings,fixtures=fixtures),ensure_ascii=False,indent=2),encoding="utf-8")
 print("Imported",len(standings),"teams and",len(fixtures),"fixtures")
if __name__=="__main__":main()
