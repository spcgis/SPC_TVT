import os
import requests, json, csv

API_KEY    = "replace with your API key here"
SERIES_ID  = "CUUR0000SA0"
START_YEAR = 1913
END_YEAR   = 2025
CHUNK_SIZE = 20

OUTPUT_DIR = r"replace with the local path you want to save"
os.makedirs(OUTPUT_DIR, exist_ok=True)

all_series = []
for chunk_start in range(START_YEAR, END_YEAR + 1, CHUNK_SIZE):
    chunk_end = min(chunk_start + CHUNK_SIZE - 1, END_YEAR)
    payload = {
        "seriesid": [SERIES_ID],
        "startyear": str(chunk_start),
        "endyear": str(chunk_end),
        "registrationKey": API_KEY
    }
    resp = requests.post(
        "https://api.bls.gov/publicAPI/v2/timeseries/data/",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    resp.raise_for_status()
    data = resp.json()
    # Save each chunk's raw JSON (optional)
    with open(os.path.join(OUTPUT_DIR, f"cpiu_raw_{chunk_start}_{chunk_end}.json"), "w") as f:
        json.dump(data, f, indent=2)
    all_series.extend(data["Results"]["series"][0]["data"])

# 2) Parse & sort the data
month_map = {
    "January": 1,  "February": 2,  "March":     3,
    "April":   4,  "May":      5,  "June":      6,
    "July":    7,  "August":   8,  "September": 9,
    "October":10,  "November":11,  "December": 12
}
month_abbr = {
    "January":  "Jan", "February": "Feb", "March":    "Mar",
    "April":    "Apr", "May":      "May", "June":     "Jun",
    "July":     "Jul", "August":   "Aug", "September":"Sep",
    "October":  "Oct", "November": "Nov", "December": "Dec"
}

# sort ascending year → month
all_series.sort(key=lambda r: (int(r["year"]), month_map[r["periodName"]]))

# build a lookup for last-year same-month CPI
records = []
for rec in all_series:
    y = int(rec["year"])
    m = month_map[rec["periodName"]]
    m_abbr = month_abbr[rec["periodName"]]
    cpi = float(rec["value"])
    records.append({"year": y, "month": m, "month_abbr": m_abbr, "cpi": cpi})

cpi_map = {(r["year"], r["month"]): r["cpi"] for r in records}

# 3) Write CSV with inflation
csv_path = os.path.join(OUTPUT_DIR, "cpiu_1913_2025.csv")
with open(csv_path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Date", "Month", "Year", "CPI", "Inflation"])
    for r in records:
        y, m, m_abbr, c = r["year"], r["month"], r["month_abbr"], r["cpi"]
        date = f"{y}-{m:02d}-01"
        prev = cpi_map.get((y-1, m))
        if prev is not None:
            inflation = 100 * (c - prev) / prev
        else:
            inflation = ""
        writer.writerow([date, m_abbr, y, c, inflation])

print(f"All done! CSV saved to:\n  {csv_path}")
