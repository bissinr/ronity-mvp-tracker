import os
import requests
import pandas as pd
from bs4 import BeautifulSoup

URL = "https://ronity.net/fluxcp/?module=ranking&action=mvp"

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

tables = soup.find_all("table")

if not tables:
    raise Exception("No table found")

table = tables[0]

rows = []

for tr in table.find_all("tr")[1:]:
    cols = [td.get_text(strip=True) for td in tr.find_all("td")]

    if len(cols) != 5:
        continue

    timestamp = cols[0]
    mvp = cols[2]
    map_name = cols[4]

    if "#" not in map_name and "db_arena" not in map_name.lower():
        rows.append({
            "timestamp": timestamp,
            "mvp": mvp,
            "map": map_name
        })

new_df = pd.DataFrame(rows)

if os.path.exists("kills.csv"):
    old_df = pd.read_csv("kills.csv")
else:
    old_df = pd.DataFrame(columns=["timestamp", "mvp", "map"])

combined = pd.concat([old_df, new_df])

combined = combined.drop_duplicates(
    subset=["timestamp", "mvp", "map"]
)

combined["timestamp"] = pd.to_datetime(combined["timestamp"])

cutoff = pd.Timestamp.now() - pd.Timedelta(days=7)

combined = combined[combined["timestamp"] >= cutoff]

combined = combined.sort_values(
    by="timestamp",
    ascending=False
)

combined.to_csv("kills.csv", index=False)

print(f"Total records: {len(combined)}")
