"""Tests on made-up persons. Results are written as passed or failed only; no number from the made-up file is kept.

  python3 test/run_tests.py
"""
import os, subprocess, sys, tempfile
import numpy as np, pandas as pd
import statsmodels.api as sm

here = os.path.dirname(os.path.abspath(__file__))
code = os.path.join(here, "..", "code")
rng = np.random.default_rng(182)
T = tempfile.mkdtemp()
majors = [f"{1000 + k}" for k in range(120)]
exp = pd.DataFrame({"major": majors, "decile": np.repeat(range(1, 11), 12)})
exp["decile_authors_filled"] = exp.decile.where(exp.decile > 6, 1)
exp.to_csv(f"{T}/exposure.tsv", sep="\t", index=False)
n = 40000
d = pd.DataFrame({"MADE UP, FOR EXECUTION ONLY": "", "ST": rng.choice(["01", "04", "05", "06"], n), "PWGTP": rng.integers(1, 200, n),
                  "AGEP": rng.integers(21, 25, n), "SCHL": 21, "SCH": 1, "FOD1P": rng.choice(majors, n), "FOD2P": "", "OCCP": "0010",
                  "WKWN": 52, "WKW": 1, "YEAR": rng.integers(2018, 2025, n)})
dec = d.FOD1P.map(exp.set_index("major").decile)
PLANT = -0.15
p = 0.7 + 0.02 * d.ST.astype(int) / 6 + 0.01 * (d.YEAR - 2021) + PLANT * ((dec == 10) & (d.YEAR == 2024))
job = rng.random(n) < p
d["ESR"], d["COW"] = np.where(job, 1, 6), np.where(job, 1, np.nan)
d["WAGP"] = np.where(job, np.exp(10 + rng.normal(0, .3, n) + 2 * PLANT * ((dec == 10) & (d.YEAR == 2024))), 0)
d["WKHP"] = 40
# the files as the Census Bureau issues them: weights of the five-year file add up to a fifth of the population in each year
d.assign(PWGTP=d.PWGTP / np.where(d.YEAR <= 2022, 5, 1)).to_csv(f"{T}/made_up.csv", index=False)
out = []
r = subprocess.run([sys.executable, "-W", "ignore", f"{code}/05_event_study.py", f"{T}/made_up.csv", f"{T}/exposure.tsv", T, "--quiet"], capture_output=True, text=True)
out.append(("the script finishes", r.returncode == 0))
e = pd.read_csv(f"{T}/event_study.tsv", sep="\t")
g = lambda y, dd, yy: e[(e.outcome == y) & (e.spec == "default") & (e.decile == dd) & (e.year == yy)].iloc[0]
a = g("employed", 10, 2024); out.append(("planted employment effect inside its interval", abs(a.estimate - PLANT) < 1.96 * a.se + 1e-9))
a = g("log_wage", 10, 2024); out.append(("planted earnings effect inside its interval", abs(a.estimate - 2 * PLANT) < 1.96 * a.se + 1e-9))
# the same regression with every effect as a dummy, in statsmodels
X = {f"{q}_{t}": ((dec == q) & (d.YEAR == t)).astype(float) for q in (7, 8, 9, 10) for t in (2018, 2019, 2020, 2021, 2023, 2024)}
D = pd.get_dummies(d.ST + d.FOD1P, dtype=float)
YD = pd.get_dummies(d.ST + "y" + d.YEAR.astype(str), dtype=float)
D = D.join(YD[[c for c in YD if not c.endswith("2022")]])        # one year left out in each state, so the design has full rank
m = sm.WLS(job.astype(float), pd.concat([pd.DataFrame(X), D], axis=1), weights=d.PWGTP).fit(
    cov_type="cluster", cov_kwds=dict(groups=d.FOD1P.astype(int), use_correction=False))
ours = e[(e.outcome == "employed") & (e.spec == "default")].set_index(["decile", "year"])
keys = [(int(k.split("_")[0]), int(k.split("_")[1])) for k in X]
out.append(("estimates equal those of the regression with every dummy and every year on one weight scale", np.allclose(ours.loc[keys].estimate, m.params[list(X)], atol=2e-5)))
out.append(("clustered errors equal, apart from the G/(G-1) factor", np.allclose(ours.loc[keys].se, m.bse[list(X)] * np.sqrt(120 / 119), atol=2e-5)))
open(os.path.join(here, "RESULT.txt"), "w").write("".join(f"{k}: {'passed' if v else 'failed'}\n" for k, v in out))
print(open(os.path.join(here, "RESULT.txt")).read(), r.stderr[-500:])
