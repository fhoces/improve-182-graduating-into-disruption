"""Equation 1 of the paper on the American Community Survey, which stands in for the confidential graduate records.

  python3 05_event_study.py <acs extract .csv.gz> <exposure.tsv> <out folder> [--quiet]

y = sum over deciles 7 to 10 and years other than 2022 of b(decile, year)
    + state-by-major effects + state-by-year effects + error;  deciles 1 to 6 pooled; errors clustered by major.
State of residence takes the place of the college. The files give no quarter, so the major-by-quarter-of-year effects drop out.
Sample: bachelor's degree as the highest, ages 21 to 24, not living in Alaska or Michigan.
Weights: the five-year file (2018 to 2022) spreads one population over its five years, so its person weights add up to about a
fifth of the population in each year. They are multiplied by 5 to stand on the scale of the one-year files of 2023 and 2024.
"""
import sys
import numpy as np, pandas as pd
from need import need, usage

usage(__doc__, 3)
src, expo, out = sys.argv[1:4]
need(src)
need(expo, how="Make it first with: python3 code/04_exposure.py inputs inputs/authors/pseo_ai out")
need(out, how="The output folder does not exist: create it.")
QUIET = "--quiet" in sys.argv
d0 = pd.read_csv(src, dtype=dict(FOD1P=str, FOD2P=str, OCCP=str, ST=str))
d0["PWGTP"] = d0.PWGTP * np.where(d0.YEAR <= 2022, 5.0, 1.0)
d0 = d0[(d0.SCHL == 21) & ~d0.ST.str.zfill(2).isin(["02", "26"])]
b = d0.FOD2P.fillna("")
d0["major"] = d0.FOD1P.where(b == "", np.where(d0.FOD1P <= b, d0.FOD1P + "_" + b, b + "_" + d0.FOD1P))
e = pd.read_csv(expo, sep="\t", dtype={"major": str}).set_index("major")
for c in ("decile", "decile_authors_filled"):
    d0[c] = d0.major.map(e[c])
print("persons without an exposure value:", int(d0.decile.isna().sum()), "of", len(d0))
d0 = d0.dropna(subset=["decile"])
wage_worker = d0.ESR.isin([1, 2]) & d0.COW.isin([1, 2, 3, 4, 5])
d0["employed"] = wage_worker.astype(float)
d0["any_job"] = d0.ESR.isin([1, 2]).astype(float)
full_year = (d0.WKWN >= 50) | ((d0.YEAR == 2018) & (d0.WKW == 1))       # weeks as a number exist from 2019 on
d0["log_wage"] = np.log(d0.WAGP.where((d0.WAGP > 0) & full_year & wage_worker))   # price levels drop out in the state-by-year effects


def demean(M, codes, w):
    sums = [np.bincount(c, w) for c in codes]
    for _ in range(2000):
        old = M.copy()
        for c, s in zip(codes, sums):
            for k in range(M.shape[1]):
                M[:, k] -= (np.bincount(c, w * M[:, k], len(s)) / s)[c]
        if np.abs(M - old).max() < 1e-9:
            return M
    raise RuntimeError("demeaning did not converge")


def run(y, lo=21, dec="decile", weighted=True, keep=None):
    d = d0[(d0.AGEP >= lo) & (d0.AGEP <= 24) & d0[y].notna()]
    if keep is not None:
        d = d[keep.reindex(d.index)]
    w = d.PWGTP.to_numpy(float) if weighted else np.ones(len(d))
    names = [(g, t) for g in (7, 8, 9, 10) for t in sorted(d.YEAR.unique()) if t != 2022]
    X = np.column_stack([((d[dec] == g) & (d.YEAR == t)).to_numpy(float) for g, t in names])
    fe = [pd.factorize(d.ST + "|" + d.major)[0], pd.factorize(d.ST + "|" + d.YEAR.astype(str))[0]]
    M = demean(np.column_stack([d[y].to_numpy(float), X]), fe, w)
    yy, XX = M[:, 0], M[:, 1:]
    A = np.linalg.inv((XX * w[:, None]).T @ XX)
    beta = A @ (XX * w[:, None]).T @ yy
    u = (yy - XX @ beta) * w
    cl = pd.factorize(d.major)[0]
    S = np.column_stack([np.bincount(cl, XX[:, k] * u) for k in range(XX.shape[1])])
    G = cl.max() + 1
    V = A @ (S.T @ S) @ A * G / (G - 1)
    r = pd.DataFrame(names, columns=["decile", "year"])
    r["estimate"], r["se"], r["n"], r["majors"] = beta, np.sqrt(np.diag(V)), len(d), G
    r["mean_2022_decile"] = [np.average(d[y][(d[dec] == g) & (d.YEAR == 2022)], weights=w[((d[dec] == g) & (d.YEAR == 2022)).to_numpy()]) for g, _ in names]
    return r


enrolled = d0.SCH.isin([2, 3])
specs = [("default", {}), ("ages 22 to 24", dict(lo=22)), ("not enrolled in school", dict(keep=~enrolled)),
         ("no person weights", dict(weighted=False)), ("authors' deciles", dict(dec="decile_authors_filled"))]
res = []
for y in ("employed", "log_wage"):
    for lab, kw in specs + ([("any employment", {})] if y == "employed" else []):
        r = run("any_job" if lab == "any employment" else y, **kw)
        r.insert(0, "spec", lab); r.insert(0, "outcome", y)
        res.append(r)
r = pd.concat(res)
r.to_csv(f"{out}/event_study.tsv", sep="\t", index=False, float_format="%.5f")

# Earnings on other samples of the survey: a look at what the stand-in can say, not a choice of the main result.
def worked(weeks, code):                       # code: the widest class of WKW that means at least that many weeks (2018 has classes only)
    return (d0.WKWN >= weeks) | ((d0.YEAR == 2018) & d0.WKW.between(1, code))


pay = np.log(d0.WAGP.where((d0.WAGP > 0) & wage_worker))
d0["pay_40"], d0["pay_any"] = pay.where(worked(40, 3)), pay
d0["pay_full"] = d0.log_wage.where(d0.WKHP >= 35)
cs = d0.major.str.contains("2102")
res = []
for lab, y, kw in (("worked 50 weeks or more (default)", "log_wage", {}), ("worked 40 weeks or more", "pay_40", {}), ("any weeks", "pay_any", {}),
                   ("50 weeks or more and 35 hours or more", "pay_full", {}), ("default, without Computer Science", "log_wage", dict(keep=~cs))):
    q = run(y, **kw)
    q = q[q.decile == 10].drop(columns="mean_2022_decile")
    q.insert(0, "sample", lab)
    res.append(q)
pd.concat(res).to_csv(f"{out}/earnings_other_samples.tsv", sep="\t", index=False, float_format="%.5f")
if not QUIET:
    print(pd.concat(res).query("year == 2024").round(4).to_string())
    print(r[(r.outcome == "employed") & (r.spec == "default")].round(4).to_string())
    print(r[(r.decile == 10) & (r.year >= 2023)].round(4).to_string())
