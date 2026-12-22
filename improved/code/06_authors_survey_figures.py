"""The authors' own figures from the American Community Survey, made again from our extract (a check of the sample and the codes).

  python3 06_authors_survey_figures.py <acs extract .csv.gz> <exposure.tsv> <out .tsv>

Bachelor's holders aged 21 to 24, all states, by the authors' deciles, 2022 and 2024, person weights.
Printed values: section 7.3 (PDF p. 43). Figure A16 (PDF p. 79) prints no values; its points were read from the drawing in the PDF.
Median income is compared as the change of decile 10 minus the change of deciles 1 to 6, so no price index enters.
"""
import sys
import numpy as np, pandas as pd
from need import need, usage

usage(__doc__, 3)
need(sys.argv[1])
need(sys.argv[2], how="Make it first with: python3 code/04_exposure.py inputs inputs/authors/pseo_ai out")
d = pd.read_csv(sys.argv[1], dtype=dict(FOD1P=str, FOD2P=str, OCCP=str, ST=str), low_memory=False)
d = d[(d.SCHL == 21) & (d.AGEP <= 24) & d.YEAR.isin([2022, 2024])]
b = d.FOD2P.fillna("")
major = d.FOD1P.where(b == "", np.where(d.FOD1P <= b, d.FOD1P + "_" + b, b + "_" + d.FOD1P))
dec = major.map(pd.read_csv(sys.argv[2], sep="\t", dtype={"major": str}).set_index("major").decile_authors_filled)
print("persons in a field or pair of fields without an exposure value, left out:", int(dec.isna().sum()), "of", len(d))
job = d.ESR.isin([1, 2])


def share(v, g, y):
    k = g & (d.YEAR == y)
    return 100 * np.average(v[k], weights=d.PWGTP[k])


def median(g, y):
    k = g & (d.YEAR == y) & job & d.COW.isin([1, 2, 3, 4, 5]) & (d.WKWN >= 40) & (d.PINCP > 0)
    s = d[k].sort_values("PINCP")
    c = s.PWGTP.cumsum()
    return np.log(s.PINCP[c >= c.iloc[-1] / 2].iloc[0])


top, low = dec == 10, dec <= 6
own, grad = job & d.COW.isin([6, 7]), d.SCH.isin([2, 3]) & (d.SCHG == 16)
r = [("self-employed, decile 10, 2022, percent", share(own, top, 2022), 1.01), ("self-employed, decile 10, 2024, percent", share(own, top, 2024), 1.49),
     ("self-employed, deciles 1 to 6, change, points", share(own, low, 2024) - share(own, low, 2022), 0.06),
     ("in graduate school, decile 10, 2022, percent", share(grad, top, 2022), 16.20), ("in graduate school, decile 10, 2024, percent", share(grad, top, 2024), 17.86),
     ("in graduate school, deciles 1 to 6, change, points", share(grad, low, 2024) - share(grad, low, 2022), -0.50),
     ("median income of wage earners, decile 10, change, log points before prices", 100 * (median(top, 2024) - median(top, 2022)), np.nan),
     ("median income of wage earners, deciles 1 to 6, change, log points before prices", 100 * (median(low, 2024) - median(low, 2022)), np.nan)]
# Figure A16, heights of the points of 2022 and 2024 in the PDF drawing; the axis runs from 9 to 12 over 140.214 points
a16 = ((391.291 - 386.478) - (248.020 - 245.898)) / 140.214 * 3 * 100
r.append(("median income of wage earners, decile 10 against deciles 1 to 6, change, log points", r[-2][1] - r[-1][1], a16))
r = pd.DataFrame(r, columns=["figure", "ours", "authors"])
r.to_csv(sys.argv[3], sep="\t", index=False, float_format="%.2f")
print(r.round(2).to_string())
