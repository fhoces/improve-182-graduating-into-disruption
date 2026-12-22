"""From the published event-study coefficients to the averages the paper prints.

  python3 01_averages.py <folder of the authors' workbooks> <out .tsv>

The paper reports averages "from 2024 onward" and does not say how the quarters are weighted. Here each quarter's
coefficient is weighted by the number of graduates of the cohort (column N of event_emp.xlsx); the simple mean is given beside it.
Quarter index: 1 = 1985Q1, so 157 = 2024Q1. The index in the coefficient names is the quarter in which the outcome is
observed; the index in the event files is the quarter of graduation, h quarters earlier.
"""
import re, sys
import numpy as np, pandas as pd
from need import need, usage

usage(__doc__, 2)
d, out = sys.argv[1], sys.argv[2]
need(*[f"{d}/{f}" for f in ("event_emp.xlsx", "feols_emp_q1.xlsx", "feols_lndearnfq_q2.xlsx", "feols_base_emp_q4.xlsx", "feols_base_emp_q8.xlsx", "feols_base_lndearnfq_q4.xlsx", "feols_base_lndearnfq_q8.xlsx")])
START = 157


def coefs(f):
    x = pd.read_excel(f"{d}/{f}", header=None)
    r = [(int(m[1]), int(m[2]), float(e)) for c, e in zip(x[0], x[1])
         if (m := re.fullmatch(r"D_g(\d+)_t(\d+)", str(c))) and pd.notna(e)]
    return pd.DataFrame(r, columns=["g", "t", "b"])


def weights(f, col, h):
    x = pd.read_excel(f"{d}/{f}").rename(columns={"eloundou_dbottom60": "g", "qtime_grad": "t", col: "w"})
    x["t"] += h
    return x[["g", "t", "w"]]


# label, coefficient file, weight file, weight column, quarters after graduation, groups, printed value, PDF page
T = [("employment, 1 quarter, decile 10", "feols_emp_q1.xlsx", "event_emp.xlsx", "N", 1, [10], -0.048, 39),
     ("earnings, 2 quarters, decile 10", "feols_lndearnfq_q2.xlsx", "event_emp.xlsx", "N", 2, [10], -0.126, 39),
     ("employment, 4 quarters, decile 10", "feols_base_emp_q4.xlsx", "event_emp.xlsx", "N", 4, [10], -0.042, 27),
     ("employment, 4 quarters, deciles 7 and 8", "feols_base_emp_q4.xlsx", "event_emp.xlsx", "N", 4, [7, 8], -0.014, 27),
     ("employment, 8 quarters, decile 10", "feols_base_emp_q8.xlsx", "event_emp.xlsx", "N", 8, [10], -0.020, 27),
     ("earnings, 4 quarters, decile 10", "feols_base_lndearnfq_q4.xlsx", "event_emp.xlsx", "N", 4, [10], -0.081, 29),
     ("earnings, 8 quarters, decile 10", "feols_base_lndearnfq_q8.xlsx", "event_emp.xlsx", "N", 8, [10], -0.033, 29)]
rows = []
for lab, cf, wf, wc, h, g, printed, page in T:
    m = coefs(cf).merge(weights(wf, wc, h), on=["g", "t"], how="left")
    m = m[(m.t >= START) & m.g.isin(g)]
    assert m.w.notna().all(), lab
    a = np.average(m.b, weights=m.w)
    rows.append((lab, len(m), round(a, 5), round(m.b.mean(), 5), printed, page,
                 "passed" if abs(a - printed) <= 0.0005 + 1e-12 else "failed"))
r = pd.DataFrame(rows, columns=["average", "n_coefficients", "weighted", "simple", "printed", "pdf_page", "check"])
r.to_csv(out, sep="\t", index=False)
print(r.to_string())
