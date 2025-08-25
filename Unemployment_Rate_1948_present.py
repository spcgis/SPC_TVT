import os
import requests
import json
import csv

API_KEY    = "replace with your API key here"
SERIES_ID  = "LNS14000000"
START_YEAR = 1948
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
    with open(
        os.path.join(OUTPUT_DIR, f"unemployment_rate_raw_{chunk_start}_{chunk_end}.json"),
        "w"
    ) as f:
        json.dump(data, f, indent=2)
    all_series.extend(data["Results"]["series"][0]["data"])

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

# Sort by year, then month order
all_series.sort(
    key=lambda rec: (
        int(rec["year"]),
        month_map[rec["periodName"]]
    )
)

# Write CSV, preserving your original headers
csv_path = os.path.join(OUTPUT_DIR, "unemployment_rate.csv")
with open(csv_path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Date",
        "Month",
        "Year",
        "Monthly Unemployment rate",
        "Monthly Unemployment in tenth"
    ])
    for rec in all_series:
        year = int(rec["year"])
        month_abbreviation = month_abbr[rec["periodName"]]
        rate = float(rec["value"])
        rate_tenth = int(round(rate * 10))
        month_number = month_map[rec["periodName"]]
        date = f"{year}-{month_number:02d}-01"
        writer.writerow([date, month_abbreviation, year, rate, rate_tenth])

print(f"All done! CSV saved to:\n  {csv_path}")
