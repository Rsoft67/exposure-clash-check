"""3,000 real company names from GLEIF (open data, CC0). Only names and countries are used."""
import csv, json, time, urllib.request
out = []
for c in ("US", "GB", "DE", "FR", "CH", "JP", "IT", "NL", "ES", "CA"):
    for p in (1, 2, 3):
        u = f"https://api.gleif.org/api/v1/lei-records?filter%5Bentity.legalAddress.country%5D={c}&filter%5Bentity.category%5D=GENERAL&page%5Bsize%5D=100&page%5Bnumber%5D={p}"
        d = json.load(urllib.request.urlopen(u, timeout=60))
        out += [(x["attributes"]["entity"]["legalName"]["name"], c) for x in d["data"]]
        time.sleep(1.2)
seen, rows = set(), []
for n, c in out:
    if n.isascii() and n not in seen: seen.add(n); rows.append((n, c))
with open("data/names.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["name", "country"]); w.writerows(rows)
print(len(rows), rows[::300])
