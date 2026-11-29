import json,re
from datetime import datetime,timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
BASE="https://oehb-handball.liga.nu/cgi-bin/WebObjects/nuLigaHBAT.woa/wa/groupPage"
STANDINGS_URL=BASE+"?championship=N%C3%96HV+26%2F27&group=218680"
MEETINGS_URL=BASE+"?displayTyp=vorrunde&displayDetail=meetings&championship=N%C3%96HV+26%2F27&group=218680"
HEADERS={"User-Agent":"Mozilla/5.0 HandballDashboard/1.0"}
TEAM_UHC="UHC Raiffeisenbank Gänserndorf"
def get_soup(url):
 r=requests.get(url,headers=HEADERS,timeout=30);r.raise_for_status()
 return BeautifulSoup(r.text,"html.parser")
def main():
 stables=get_soup(STANDINGS_URL).find_all("table")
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
 soup=get_soup(MEETINGS_URL)
 raw=soup.get_text(" ",strip=True).replace("\\xa0"," ")
 teams=[x["team"].replace("  "," ").strip() for x in standings]
 teams=sorted(set(teams+[TEAM_UHC]),key=len,reverse=True)
 pattern=re.compile(r"(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\\s+)?(?:(?P<date>\\d{2}\\.\\d{2}\\.\\d{4})\\s+)?(?P<time>\\d{2}:\\d{2})\\s+(?P<place>\\d{2}-[\\w-]+)\\s+(?P<number>\\d{6})\\s+")
 matches=list(pattern.finditer(raw))\n print("DEBUG records",len(matches),"uhc_pos",raw.find(TEAM_UHC),"regex",pattern.pattern)\n print("DEBUG around UHC",raw[max(0,raw.find(TEAM_UHC)-100):raw.find(TEAM_UHC)+180])
 fixtures=[];current_date=""
 for i,m in enumerate(matches):
  if m.group("date"):current_date=m.group("date")
  end=matches[i+1].start() if i+1<len(matches) else len(raw)
  segment=raw[m.end():end].strip()
  if TEAM_UHC not in segment:continue
  opponent=next((t for t in teams if t!=TEAM_UHC and t in segment),None)
  if not opponent:continue
  home_first=segment.find(TEAM_UHC)<segment.find(opponent)
  score_match=re.search(r"(\\d{1,2}:\\d{1,2})\\s*$",segment)
  score=score_match.group(1) if score_match else ""
  if score=="0:0":score=""
  fixtures.append(dict(date=current_date,time=m.group("time"),home=TEAM_UHC if home_first else opponent,away=opponent if home_first else TEAM_UHC,score=score))
 if not fixtures:raise RuntimeError("No UHC Gänserndorf meetings parsed from nuLiga total schedule")
 fixtures.sort(key=lambda x:(datetime.strptime(x["date"],"%d.%m.%Y"),x["time"]))
 Path("data.json").write_text(json.dumps(dict(source=MEETINGS_URL,fetched_at=datetime.now(timezone.utc).isoformat(),standings=standings,fixtures=fixtures),ensure_ascii=False,indent=2),encoding="utf-8")
 print("Imported",len(standings),"table rows and",len(fixtures),"UHC Gänserndorf meetings")
 for x in fixtures:print(x["date"],x["time"],x["home"],"-",x["away"],x["score"])
if __name__=="__main__":main()
