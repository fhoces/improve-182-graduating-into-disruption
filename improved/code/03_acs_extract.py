"""Extract from the ACS public use person files the rows and columns the chain uses.

  python3 03_acs_extract.py <folder with the zips> <out .csv.gz>

Zips: pums_2022_5yr.zip (2018-2022), pums_2023_1yr.zip, pums_2024_1yr.zip (csv_pus.zip of the Census Bureau, renamed).
Kept: ages 21 to 29, bachelor's degree as the highest (SCHL 21) and higher degrees (22 to 24, needed only for the count check).
YEAR is the survey year: the first four characters of SERIALNO in the five-year file.
"""
import sys, zipfile
import pandas as pd
from need import need, usage

usage(__doc__, 2)
src, out = sys.argv[1], sys.argv[2]
need(*[f"{src}/{n}" for n in ("pums_2022_5yr.zip", "pums_2023_1yr.zip", "pums_2024_1yr.zip")])
want = ["SERIALNO", "ST", "STATE", "ADJINC", "PWGTP", "AGEP", "SCHL", "SCH", "FOD1P", "FOD2P", "OCCP", "SOCP", "ESR", "COW",
        "WAGP", "PINCP", "SCHG", "WKWN", "WKW", "WKHP", "JWTRNS"]
parts = []
for name, year in (("pums_2022_5yr.zip", None), ("pums_2023_1yr.zip", 2023), ("pums_2024_1yr.zip", 2024)):
    z = zipfile.ZipFile(f"{src}/{name}")
    for member in sorted(n for n in z.namelist() if n.endswith(".csv")):
        cols = pd.read_csv(z.open(member), nrows=0).columns
        use = [c for c in want if c in cols]
        kept = 0
        for ch in pd.read_csv(z.open(member), usecols=use, dtype=str, chunksize=500_000):
            age, sch = pd.to_numeric(ch.AGEP), pd.to_numeric(ch.SCHL)
            ch = ch[age.between(21, 29) & sch.between(21, 24)].copy()
            ch["YEAR"] = ch.SERIALNO.str[:4].astype(int) if year is None else year
            parts.append(ch.rename(columns={"STATE": "ST"}))
            kept += len(ch)
        print(name, member, "columns", len(use), "rows kept", kept, flush=True)
d = pd.concat(parts, ignore_index=True).drop(columns="SERIALNO")
d["FOD1P"] = d.FOD1P.str.zfill(4)
d["FOD2P"] = d.FOD2P.str.zfill(4)
d["OCCP"] = d.OCCP.str.zfill(4)
d.to_csv(out, index=False)
print("rows", len(d)); print(d.groupby("YEAR").size().to_string())
