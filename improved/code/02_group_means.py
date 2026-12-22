"""Equation 1 collapsed to the group means the Census Bureau disclosed (a diagnostic).

  python3 02_group_means.py <folder of the authors' workbooks> <out .tsv>

For group g and quarter t: [y(g,t) - y(g, same quarter of 2022)] - [the same change for deciles 1 to 6].
This is Equation 1 with group-by-quarter-of-year and quarter effects only. The college effects cannot be applied to group means,
so the result also carries changes in the mix of colleges and majors.
"""
import re, sys
import numpy as np, pandas as pd
from need import need, usage

usage(__doc__, 2)
d, out = sys.argv[1], sys.argv[2]
need(*[f"{d}/{f}" for f in ("event_emp.xlsx", "event_lndearnfq_q2.xlsx", "feols_emp_q1.xlsx", "feols_lndearnfq_q2.xlsx")])
res, summ = [], []
for lab, ev, y, w, h, cf in (("employment", "event_emp.xlsx", "emp_m_1", "N", 1, "feols_emp_q1.xlsx"),
                             ("earnings", "event_lndearnfq_q2.xlsx", "ln_dom_job_earn_fq_2", "n_emp_fq_2", 2, "feols_lndearnfq_q2.xlsx")):
    e = pd.read_excel(f"{d}/{ev}").rename(columns={"eloundou_dbottom60": "g", "qtime_grad": "t"})
    e["t"] += h
    e = e.dropna(subset=[y])
    if lab == "employment":
        e["m"] = e[y] / e[w]        # the workbook gives the number employed
    else:
        e["m"] = e[y]
    e["qoy"] = (e.t - 1) % 4
    base = e[e.t.between(149, 152)].set_index(["g", "qoy"]).m
    e["dm"] = e.m - [base[(g, q)] for g, q in zip(e.g, e.qoy)]
    ref = e[e.g == 1].set_index("t").dm
    e["did"] = e.dm - e.t.map(ref)
    x = pd.read_excel(f"{d}/{cf}", header=None)
    b = {(int(m[1]), int(m[2])): float(v) for c, v in zip(x[0], x[1]) if (m := re.fullmatch(r"D_g(\d+)_t(\d+)", str(c))) and pd.notna(v)}
    e["published"] = [b.get((g, t), np.nan) for g, t in zip(e.g, e.t)]
    e["outcome"] = lab
    e = e[e.g > 1]
    res.append(e[["outcome", "g", "t", w, "m", "did", "published"]].rename(columns={w: "n"}))
    for g in (7, 8, 9, 10):
        p = e[(e.g == g) & (e.t >= 157)]
        s = e[(e.g == g) & e.published.notna()]
        summ.append((lab, g, len(p), np.average(p.did, weights=p[w]), np.average(p.published, weights=p[w]), s.did.corr(s.published)))
pd.concat(res).to_csv(out, sep="\t", index=False, float_format="%.5f")
s = pd.DataFrame(summ, columns=["outcome", "decile", "quarters", "from_group_means", "published_regression", "corr_all_quarters"])
s.to_csv(out.replace(".tsv", "_summary.tsv"), sep="\t", index=False, float_format="%.5f")
print(s.round(4).to_string())
