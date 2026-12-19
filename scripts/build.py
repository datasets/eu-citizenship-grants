"""Build grants of citizenship in European countries since 1998 from Eurostat dataset migr_acq (acquisition of
citizenship), all ages and both sexes, via the dissemination API:
https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/migr_acq/A..COMPLET.TOTAL.NR.T.?format=SDMX-CSV
with English names of previous citizenships from Eurostat's CITIZEN code list. Writes data/citizenship-grants.csv
(totals) and data/grants-by-previous-citizenship.csv. Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/migr_acq/A..COMPLET.TOTAL.NR.T.?format=SDMX-CSV"
CODELIST = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/CITIZEN"
GEO = {
    "EU27_2020": "European Union (27)", "AL": "Albania", "AM": "Armenia", "AT": "Austria", "AZ": "Azerbaijan", "BY": "Belarus", "GE": "Georgia", "LI": "Liechtenstein", "MD": "Moldova", "SM": "San Marino", "UA": "Ukraine", "BA": "Bosnia and Herzegovina",
    "BE": "Belgium", "BG": "Bulgaria", "CH": "Switzerland", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany",
    "DK": "Denmark", "EE": "Estonia", "EL": "Greece", "ES": "Spain", "FI": "Finland", "FR": "France", "HR": "Croatia",
    "HU": "Hungary", "IE": "Ireland", "IS": "Iceland", "IT": "Italy", "LT": "Lithuania", "LU": "Luxembourg",
    "LV": "Latvia", "ME": "Montenegro", "MK": "North Macedonia", "MT": "Malta", "NL": "Netherlands", "NO": "Norway",
    "PL": "Poland", "PT": "Portugal", "RO": "Romania", "RS": "Serbia", "RU": "Russia", "SE": "Sweden", "SI": "Slovenia",
    "SK": "Slovakia", "TR": "Türkiye", "UK": "United Kingdom", "XK": "Kosovo",
}
SKIP_GEO = {"EU27_2007", "EU28"}
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional"}
TOTALS = {"TOTAL": "grants", "EU27_2020_FOR": "from_other_eu", "NEU27_2020_FOR": "from_outside_eu"}
EXTRA = {"STLS", "UNK", "RNC"}  # stateless, unknown, recognised non-citizens (Latvia); kept alongside country codes


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300).read()


def labels():
    root = ET.fromstring(get(CODELIST))
    out = {}
    for code in root.iter("{http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure}Code"):
        for n in code.findall("{http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common}Name"):
            if n.get("{http://www.w3.org/XML/1998/namespace}lang") == "en":
                out[code.get("id")] = n.text
    return out


def main():
    names = labels()
    totals, detail = {}, []
    for r in csv.DictReader(io.StringIO(get(URL).decode("utf-8-sig"))):
        assert r["agedef"] == "COMPLET" and r["age"] == "TOTAL" and r["sex"] == "T" and r["unit"] == "NR", r
        if r["OBS_VALUE"] == "" or r["geo"] in SKIP_GEO:
            continue
        assert r["geo"] in GEO, f"new geography {r['geo']}: add it to GEO"
        assert set(r["OBS_FLAG"]) <= set(FLAGS), f"new flag {r['OBS_FLAG']}: add it to FLAGS"
        key, n, c = (r["geo"], int(r["TIME_PERIOD"])), int(float(r["OBS_VALUE"])), r["citizen"]
        if c in TOTALS:
            t = totals.setdefault(key, {"flags": set()})
            t[TOTALS[c]] = n
            if c == "TOTAL":
                t["flags"] |= set(r["OBS_FLAG"])
        elif (len(c) == 2 and c.isalpha()) or c in EXTRA:
            if n > 0:  # zero rows are left out
                detail.append([r["geo"], GEO[r["geo"]], key[1], c, names[c], n])
    order = list(GEO)
    rows = [[g, GEO[g], y] + [t.get(c, "") for c in TOTALS.values()] + ["; ".join(FLAGS[f] for f in "bep" if f in t["flags"])]
            for (g, y), t in sorted(totals.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1])) if "grants" in t]
    assert len(rows) > 700 and any(r[0] == "EU27_2020" and r[2] >= 2024 for r in rows), len(rows)
    with open(ROOT / "data" / "citizenship-grants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["geo_code", "country", "year"] + list(TOTALS.values()) + ["notes"])
        w.writerows(rows)
    detail.sort(key=lambda r: (order.index(r[0]), r[2], -r[5], r[3]))
    with open(ROOT / "data" / "grants-by-previous-citizenship.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["geo_code", "country", "year", "previous_citizenship_code", "previous_citizenship", "grants"])
        w.writerows(detail)
    print(f"{len(rows)} country-years, {len(detail)} rows by previous citizenship")


if __name__ == "__main__":
    main()
