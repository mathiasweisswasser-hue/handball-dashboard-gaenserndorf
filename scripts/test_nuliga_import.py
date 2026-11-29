import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone

URL = "https://oehb-handball.liga.nu/cgi-bin/WebObjects/nuLigaHBAT.woa/wa/groupPage?championship=N%C3%96HV+26%2F27&group=218680"

def main():
    headers = {"User-Agent": "Mozilla/5.0 (compatible; HandballDashboard/1.0)"}
    response = requests.get(URL, headers=headers, timeout=30)
    print("HTTP_STATUS:", response.status_code)
    print("FINAL_URL:", response.url)
    print("CONTENT_TYPE:", response.headers.get("content-type"))
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    print("PAGE_TITLE:", soup.title.get_text(" ", strip=True) if soup.title else "(no title)")
    print("FETCHED_AT_UTC:", datetime.now(timezone.utc).isoformat())
    tables = soup.find_all("table")
    print("TABLE_COUNT:", len(tables))
    for index, table in enumerate(tables, 1):
        rows = []
        for tr in table.find_all("tr"):
            cells = [cell.get_text(" ", strip=True) for cell in tr.find_all(["th", "td"])]
            if cells:
                rows.append(" | ".join(cells))
        print(f"TABLE_{index}_ROWS:")
        for row in rows[:25]:
            print(row)
    text = soup.get_text(" ", strip=True)
    print("PAGE_TEXT_SAMPLE:", text[:5000])
    if not tables and "Stockerau" not in text and "Gänserndorf" not in text:
        raise SystemExit("No recognizable group table found; inspect page text above.")

if __name__ == "__main__":
    main()
