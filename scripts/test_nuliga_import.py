import json,re
from datetime import datetime,timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
BASE="https://oehb-handball.liga.nu/cgi-bin/WebObjects/nuLigaHBAT.woa/wa/groupPage"
STANDINGS_URL=BASE+"?championship=N%C3%96HV+26%2F27&group=218680"
MEETINGS_URL=BASE+"?displayTyp=vorrunde&displayDetail=meetings&championship=N%C3%96HV+26%2F27&group=218680"
HEADERS={"User-Agent":"Mozilla/5.0 HandballDashboard/1.0"}
def get_soup(url):
 r=requests.get(url,headers=HEADERS,timeout=30);r.raise_for_status()
 return BeautifulSoup(r.text,"html.parser")
def main():
 standings_soup=get_soup(STANDINGS_URL)
 stables=standings_soup.find_all("table")
 if not stables:raise RuntimeError("nuLiga standings table missing")
 standings=[]
 for tr in stables[0].find_all("tr"):
  c=[x.get_text(" ",strip=True) for x in tr.find_all(["th","td"],recursive=False)]
  off=1 if c and c[0]=="" else 0
  if len(c)>=off+9 and c[off].isdigit() and ":" in c[off+6]:
   v=c[off:off+9]
   standings.append(dict(rank=int(v[0]),team=v[1],matches=v[2],wins=v[3],draws=v[4],losses=v[5],goals=v[6],diff=v[7],points=v[8]))
 if not any("Gänserndorf" in x["team"] for x in standings):raise RuntimeError("Standings validation failed")
 if not any("Hypo NÖ 3" in x["team"] for x in standings):
  standings.append(dict(rank="–",team="Hypo NÖ 3 (a.K.)",matches="–",wins="–",draws="–",losses="–",goals="–",diff="–",points="a.K."))
 meetings_soup=get_soup(MEETINGS_URL)
 mtables=meetings_soup.find_all("table")
 if not mtables:raise RuntimeError("nuLiga meetings table missing")
 fixtures=[];day=""
 for tr in mtables[0].find_all("tr"):
  c=[x.get_text(" ",strip=True).replace("\\xa0"," ") for x in tr.find_all(["th","td"],recursive=False)]
  if len(c)<8:continue
  if re.fullmatch(r"\\d{2}\\.\\d{2}\\.\\d{4}",c[1] or ""):day=c[1]
  time=c[2]
  if not re.fullmatch(r"\\d{2}:\\d{2}",time or ""):continue
  home,away,score=c[5],c[6],c[7]
  if not home or not away or home in ("Heimverein","Gastverein"):continue
  if not re.fullmatch(r"\\d+:\\d+",score or "") or score=="0:0":score=""
  fixtures.append(dict(date=day,time=time,home=home,away=away,score=score))
 if not fixtures:raise RuntimeError("No fixtures parsed from nuLiga meetings table")
 if not any("Gänserndorf" in x["home"] or "Gänserndorf" in x["away"] for x in fixtures):
  raise RuntimeError("UHC Gänserndorf fixtures missing from meetings")
 Path("data.json").write_text(json.dumps(dict(source=MEETINGS_URL,fetched_at=datetime.now(timezone.utc).isoformat(),standings=standings,fixtures=fixtures),ensure_ascii=False,indent=2),encoding="utf-8")
 uhc=sum("Gänserndorf" in x["home"] or "Gänserndorf" in x["away"] for x in fixtures)
 print("Imported",len(standings),"table rows and",len(fixtures),"total meetings;",uhc,"UHC Gänserndorf fixtures")
if __name__=="__main__":main()
