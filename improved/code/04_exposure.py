"""AI exposure of each college major from public data, and the exposure deciles.

  python3 04_exposure.py <inputs folder> <authors' repository folder> <out folder> [--grid]

1. GPT-4 Beta score of each O*NET occupation (occ_level.csv, column dv_rating_beta), averaged to 6-digit SOC.
2. SOC to the ACS occupation codes: exact code, else the aggregate code of the 2018 Census list that covers it.
3. Major = field of degree. A double major is its own major (the order of the two fields does not matter).
4. Exposure of a field = mean score over its bachelor's holders aged 21 to 29, 2018 to 2022, by person weight; a double
   major counts in both of its fields. Exposure of a double major = mean of its two fields.
5. Deciles: majors sorted by exposure, cut at each tenth of the graduates.
--grid compares the readings of the steps the paper leaves open with the authors' exposure file. It uses no outcome.
"""
import os, re, sys
import numpy as np, pandas as pd
from need import need, usage

usage(__doc__, 3)
inp, auth, out = sys.argv[1:4]
need(f"{inp}/acs_young_graduates.csv.gz", f"{inp}/public/occ_level.csv", f"{inp}/public/2018-occupation-code-list-and-crosswalk.xlsx",
     f"{auth}/non_t13-26_data/fod_aix.csv", f"{auth}/disclosed_t13_data/CBDRB-FY26-CES011-11/n_major_2018-2022.xlsx")
need(out, how="The output folder does not exist: create it.")
GRID = "--grid" in sys.argv
F = dict(FOD1P=str, FOD2P=str, OCCP=str, ST=str)
acs = pd.read_csv(f"{inp}/acs_young_graduates.csv.gz", dtype=F)
acs = acs[acs.SCHL == 21]


def occ_scores(fill):
    o = pd.read_csv(f"{inp}/public/occ_level.csv")
    o["soc"] = o["O*NET-SOC Code"].str[:7]
    soc = o.groupby("soc").dv_rating_beta.mean()
    c = pd.read_excel(f"{inp}/public/2018-occupation-code-list-and-crosswalk.xlsx", sheet_name="2018 Census Occ Code List", header=None, dtype=str)
    c = c[c[2].astype(str).str.fullmatch(r"\d{4}")][[2, 3]]
    pats = [(k, q.strip()) for k, p in zip(c[2], c[3]) for q in re.split(r"[,;]\s*", str(p)) if re.fullmatch(r"\d\d-[\dX]{4}", q.strip())]
    exact = {q: k for k, q in pats if "X" not in q}
    pre = [(k, q.split("X")[0] if "X" in q else q.rstrip("0")) for k, q in pats if "X" in q or q.endswith("0")]
    rows = []
    for s, v in soc.items():
        if s in exact:
            rows.append((exact[s], v))
            continue
        cand = [(len(p), k) for k, p in pre if s.startswith(p)]
        if cand:
            m = max(cand)[0]
            rows += [(k, v) for n, k in cand if n == m]
    r = pd.DataFrame(rows, columns=["occ", "x"]).groupby("occ").x.mean()
    if fill == "minor":
        for k, q in pats:
            if k not in r.index:
                v = soc[soc.index.str.startswith(q[:4])]
                if len(v):
                    r[k] = v.mean()
    return r


def exposure(fill="none", who="any", doubles="own", cond=False):
    d = acs[acs.YEAR <= 2022].copy()
    if who == "employed":
        d = d[d.ESR.isin([1, 2])]
    d["x"] = d.OCCP.map(occ_scores(fill))
    d = d.dropna(subset=["x"])
    one = d[d.FOD2P.isna()].assign(major=lambda z: z.FOD1P)
    two = d[d.FOD2P.notna()]
    pair = two.assign(major=two.FOD1P + "_" + two.FOD2P)
    long = [one, pair]
    if doubles == "both":            # a double major also counts in each of its two fields
        long += [two.assign(major=two.FOD1P), two.assign(major=two.FOD2P)]
    e = pd.concat(long)
    g = e.groupby("major")
    r = pd.DataFrame({"exposure": (e.x * e.PWGTP).groupby(e.major).sum() / g.PWGTP.sum(), "n_acs": g.size(), "w_acs": g.PWGTP.sum()})
    return r


pub = pd.read_csv(f"{auth}/non_t13-26_data/fod_aix.csv", dtype={"acs_code": str}).set_index("acs_code").eloundou_mean


def compare(r):
    j = r.join(pub, how="inner")
    s = j[~j.index.str.contains("_")]
    gap = (s.exposure - s.eloundou_mean)
    return len(s), s.exposure.corr(s.eloundou_mean), gap.abs().median(), gap.abs().max(), gap.mean()


if GRID:
    rows = []
    for fill in ("none", "minor"):
        for who in ("any", "employed"):
            for dbl in ("own", "both"):
                rows.append((fill, who, dbl, *compare(exposure(fill, who, dbl))))
    g = pd.DataFrame(rows, columns=["unrated_occupations", "persons", "double_majors", "majors", "corr", "median_abs_gap", "max_abs_gap", "mean_gap"])
    g.to_csv(f"{out}/exposure_grid.tsv", sep="\t", index=False, float_format="%.5f")
    print(g.to_string())
    sys.exit()

# Readings frozen on the authors' exposure file, before any outcome was computed: unrated occupations dropped, anyone with
# an occupation, double majors counted in both fields, and a double major scored as the mean of its two fields.
def pair_id(a, b):
    return a.where(b.isna(), np.where(a <= b.fillna(""), a + "_" + b.fillna(""), b.fillna("") + "_" + a))


def norm(k):
    return "_".join(sorted(k.split("_")))


def deciles(x, w):
    """Cut at each tenth of the graduates; a major that straddles a cut goes where the middle of its graduates falls."""
    k = x.sort_values(kind="stable").index
    c = w[k].cumsum()
    return (np.floor(10 * (c - w[k] / 2) / c.iloc[-1]).astype(int) + 1).clip(upper=10)


single = exposure("none", "any", "both").exposure
d = acs[acs.YEAR <= 2022]
g = d.PWGTP.groupby(pair_id(d.FOD1P, d.FOD2P)).agg(["sum", "size"])
r = pd.DataFrame({"exposure": [np.mean([single.get(f, np.nan) for f in k.split("_")]) for k in g.index],
                  "graduates_acs": g["sum"], "n_acs": g["size"]}, index=g.index).dropna()
r.index.name = "major"
r["decile"] = deciles(r.exposure, r.graduates_acs)
nm = pd.read_excel(f"{auth}/disclosed_t13_data/CBDRB-FY26-CES011-11/n_major_2018-2022.xlsx", dtype={"acs_code": str})
nm = nm[nm.acs_code != "RESIDUAL"].set_index("acs_code")
r["exposure_authors"] = pub.rename(index=norm)
r["decile_authors"] = nm.iloc[:, 0].rename(index=norm)
# the authors' cut points applied to majors they do not list one by one (small fields and small double majors), for the variant
f2 = pub.reindex(single.index).fillna(single)
r["exposure_authors_filled"] = [np.mean([f2[f] for f in k.split("_")]) for k in r.index]
r["exposure_authors_filled"] = r.exposure_authors.fillna(r.exposure_authors_filled)
lo = r.groupby("decile_authors").exposure_authors.min()
hi = r.groupby("decile_authors").exposure_authors.max()
cuts = [(hi[a] + lo[b]) / 2 for a, b in ((1, 7), (7, 8), (8, 9), (9, 10))]
filled = pd.Series(np.array([1, 7, 8, 9, 10])[np.searchsorted(cuts, r.exposure_authors_filled)], index=r.index)
r["decile_authors_filled"] = r.decile_authors.fillna(filled).astype(int)
r.sort_values("exposure").to_csv(f"{out}/exposure.tsv", sep="\t", float_format="%.6f")
# the same file without any column of the authors
r.sort_values("exposure")[["exposure", "graduates_acs", "n_acs", "decile"]].to_csv(f"{out}/exposure_ours.tsv", sep="\t", float_format="%.6f")

j = r.dropna(subset=["decile_authors"]).copy()
j["grp"] = j.decile.where(j.decile > 6, 1)
cut = deciles(pub.loc[nm.index], nm.N)
cut = cut.where(cut > 6, 1).reindex(nm.index)
s, p = j[~j.index.str.contains("_")], j[j.index.str.contains("_")]
gs, gp = (s.exposure - s.exposure_authors).abs(), (p.exposure - p.exposure_authors).abs()
same = (j.grp == j.decile_authors).sum()
lines = [
    f"single majors: {len(s)}; correlation {s.exposure.corr(s.exposure_authors):.4f}; median gap {gs.median():.4f}; largest gap {gs.max():.4f}: "
    + ("passed" if s.exposure.corr(s.exposure_authors) >= 0.99 and gs.median() < 0.01 else "failed"),
    f"double majors: {len(p)}; median gap {gp.median():.4f}; largest gap {gp.max():.4f}",
    f"majors in the same group (1 to 6, 7, 8, 9, 10): {same} of {len(j)}: " + ("passed" if same / len(j) >= 0.9 else "failed (90 percent asked)"),
    f"decile 10: {((j.grp == 10) & (j.decile_authors == 10)).sum()} of the authors' {(j.decile_authors == 10).sum()} listed majors; {((j.grp == 10) & (j.decile_authors != 10)).sum()} of ours not theirs",
    f"the cut rule alone, on the authors' exposure and counts: {(cut == nm.iloc[:, 0]).sum()} of {len(nm)}",
]
open(f"{out}/exposure_check.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
print(j[(j.grp == 10) != (j.decile_authors == 10)][["exposure", "exposure_authors", "decile", "decile_authors"]].to_string())
