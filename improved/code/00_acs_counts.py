"""Persons in our ACS extract against the counts in the authors' work-from-home file.

  python3 00_acs_counts.py <acs extract .csv.gz> <authors' acs_fod-wfh csv> <out .tsv>

The authors' column perwt holds a count of persons with an answer on the journey to work, with a double major counted in both fields.
"""
import sys
import pandas as pd
from need import need, usage

usage(__doc__, 3)
need(sys.argv[1], sys.argv[2])
d = pd.read_csv(sys.argv[1], dtype=dict(FOD1P=str, FOD2P=str), low_memory=False)
d = d[(d.SCHL == 21) & d.JWTRNS.notna()]
two = d[d.FOD2P.notna()]
L = pd.concat([d.assign(f=d.FOD1P), two.assign(f=two.FOD2P)])
L["home"] = (L.JWTRNS == 11) * L.PWGTP
g = L.groupby(["YEAR", "f"]).agg(ours=("f", "size"), home=("home", "sum"), w=("PWGTP", "sum"))
g["wfh_ours"] = g.home / g.w
a = pd.read_csv(sys.argv[2], dtype={"FOD1": str}).dropna(subset=["year"])
a["YEAR"] = a.year.astype(int); a["f"] = a.FOD1.str.zfill(4)
j = g.join(a[a.YEAR.between(2018, 2024)].set_index(["YEAR", "f"])[["perwt", "wfh"]], how="outer")
y = j.groupby("YEAR")[["ours", "perwt"]].sum()
y["cells"] = j.groupby("YEAR").size()
y["cells_equal"] = (j.ours == j.perwt).groupby("YEAR").sum()
y["largest_gap_in_home_share"] = (j.wfh_ours - j.wfh).abs().groupby("YEAR").max()
y["equal_to_authors"] = y.ours == y.perwt
# the authors' counts are used here and not written out
y = y.drop(columns="perwt")
y.to_csv(sys.argv[3], sep="\t", float_format="%.6f")
print(y.to_string())
