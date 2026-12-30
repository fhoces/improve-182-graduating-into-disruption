# Improvement report: Graduating into Disruption

| | |
|---|---|
| Study | Graduating into Disruption: Labor Market Outcomes for AI-Exposed College Majors |
| Authors | Cody Orr, Lee C. Tucker and Lawrence Warren, 2026 |
| Version used | Census Bureau working paper CES-26-56, September 2026, https://www.census.gov/library/working-papers/2026/adrm/CES-WP-26-56.html |
| Census score before | 3 of 6: data private; code not published |
| Census score after | 4 of 6: the whole chain runs from public data and the main number misses; marks "our code" and "stand-in data" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (searches, plan, code and checks; a second check by another agent on the same model), under the census project's improvement protocol |
| Cost | 5.13 dollars at API list prices: 3.03 for the searches, plan, code and checks and 2.10 for the second check, both of 22 December |

## 1. Summary
The paper's graduate records are confidential and its code is not published. This work adds code, written from the paper, that
runs from public data to the main result, with the American Community Survey standing in for the graduate records. It gives a
fall in employment of 3.9 percentage points for the most AI-exposed majors, against the published 4.8, so the study moves
from 3 to 4 of 6. The survey cannot measure the paper's other main result, pay in the first job after graduation.

## 2. What the authors published
- **GitHub**, https://github.com/orrcody/pseo_ai, last changed on 17 September 2026: 13 workbooks of results cleared by the
  Census Bureau, a file of exposure scores by major, a file of work-from-home rates, seven figures and the paper. It holds no
  code and states no license.
- Searched on 22 December 2026 with nothing more found: the Census Bureau page, the first author's publication pages, the
  second author's GitHub account, GitHub by title, OSF and Harvard Dataverse. The third author's pages were not looked at.
- Not answered that day: Zenodo and openICPSR returned errors. Zenodo had returned nothing on 18 November 2026.

## 3. What was improved
All code is in `code/`.

- **The printed averages.** The paper prints averages from 2024 on and does not say how it weights the quarters. A short script
  gets them from the published coefficients.
- **Exposure and deciles.** Code that builds the exposure of each major from the survey and the occupation scores, and sorts
  majors into deciles. The authors published the values but not the steps.
- **The event study.** Equation 1 of the paper (PDF p. 15), estimated on bachelor's holders aged 21 to 24 in the survey. State
  of residence takes the place of the college.

## 4. How it was checked
One agent built the work and ran the checks. A second agent ran everything again from the raw files and looked for errors. The
deciles and the regression code were fixed before any outcome was computed. One error was corrected after that.

- **Error corrected.** The survey comes in a five-year file for 2018 to 2022 and one-year files after it. The weights of the
  five-year file are about five times smaller, so 2022 counted a fifth of 2024. They now stand on one scale. The employment
  result moved from -3.7 to -3.9 and earnings did not move. A test that fails on the old code was added. The Census Bureau's
  one-year file for 2022 gives -4.0 and +6.8, so both results miss either way.

- **Main number: does not match.** The rule asked for the printed digit or a gap of at most 4 percent.

| Decile 10 against deciles 1 to 6, change since 2022 | Published | Here, 2024 | Standard error | Verdict |
|---|---|---|---|---|
| Employment, percentage points | -4.8 | -3.9 | 1.5 | misses, same direction |
| Earnings, log points | -12.6 | +7.3 | 3.6 | misses, opposite direction; not the same measure, see below |

- **The employment result is weak evidence on its own.** Its 95 percent interval runs from -6.9 to -0.8, which holds the
  published number. The same regression gives -3.5 for 2019, so 2024 looks like 2019 in the survey. The authors' data do not
  show such a gap before the pandemic (PDF pp. 18, 20).
- **The earnings result is not evidence against the paper.** The paper measures pay in the second quarter after graduation. The
  survey asks for pay over the past 12 months and gives no graduation date. Our sample keeps people who worked 50 weeks or
  more, so it leaves out most people who finished college and started work within the year. The authors make the same point about their own use of the
  survey (footnote 29, PDF p. 44). Their own survey figure also shows no fall: median income of wage earners in decile 10
  rises by about 6 log points against deciles 1 to 6 from 2022 to 2024 (Figure A16, PDF p. 79, read from the drawing). By
  their definition our files give +1. Our interval, +0.2 to +14.4, does not reach -12.6, but the two numbers measure different things.
- **The earnings result is also unstable.** The same regression gives +5.9 for 2020 and -2.4 for 2023. For 2024 it gives +2.9
  for full-time workers and +2.1 without Computer Science majors, neither distinguishable from zero.
- **No error of ours was found behind the opposite sign.** Field codes, inflation, zero pay, imputed answers, weights, reference
  year and standard errors were each checked (`out/checks.txt`).
- **The printed averages: 7 of 7 match** when each quarter is weighted by its graduates (PDF pp. 27, 29, 39).
- **Survey sample: passed.** The number of persons equals the authors' count in each of the seven years. The share of decile 10
  in graduate school in 2024 is 17.86 percent, as printed (PDF p. 43). The other printed shares are within half a point.
- **Exposure: passed.** For 142 single majors the correlation with the authors' values is 0.995 and the median gap 0.003.
- **Deciles: fell short.** 133 of 151 majors (88 percent) fall in the authors' group; the check asked for 90. Decile 10 holds
  14 of the authors' 17 listed majors. It misses Journalism, Business Economics, and Computer Networking, and adds Accounting.
  With the authors' own deciles the employment result is -4.1, still a miss.
- **Published group means: fell short.** Simple changes in the group means give -5.3 for employment and -8.9 for earnings. The
  gap from -4.8 and -12.6 is what the college and major effects do in the authors' regression.
- **Variants.** Six versions of the employment regression give -2.8 to -4.1. Five of the earnings regression give +4.8 to +7.4.
- **Tests on made-up persons: 5 of 5 passed.** The regression equals a standard library's.
- **Second run: every output file is identical.**

## 5. What it does not do
- It does not test the paper's finding on its own data. The survey counts every bachelor's holder aged 21 to 24 in a year, many
  of whom graduated before 2024. The paper follows graduates one quarter after they finish.
- It does not say whether first earnings fell. The +7.3 describes young graduates already in steady work, some of them years
  after graduation. The paper's -12.6 describes new graduates in their first months. Both can be true. Why the survey figure is
  positive is not known.
- It covers one year after 2023. The paper's results run to the third quarter of 2025.
- It does not cover the results by industry, job switching or longer horizons beyond the printed averages.

## 6. Choices the paper does not state
Each is in `out/choices.tsv`. The ones that matter:
- Weights of the averages from 2024 on: graduates of each cohort.
- Exposure: occupations without a score are dropped, and a double major counts in both of its fields. These readings were the
  closest to the authors' published values.
- Deciles: cut at each tenth of graduates, not of majors.
- Employment in the survey: a wage or salary job, since state records leave out the self-employed.
- Earnings in the survey: people who worked 50 weeks or more. The authors ask for 40 in their own survey figure, which gives +6.3.
- Fields the survey added in 2023 and pairs of fields not seen before have no exposure value: 376 of 203,148 persons are left out.

## 7. How to get the data
- **Survey:** American Community Survey public use files, Census Bureau, free. `code/fetch_inputs.sh` downloads them.
- **Occupation scores:** `occ_level.csv`, https://github.com/openai/GPTs-are-GPTs, free.
- **The authors' files:** https://github.com/orrcody/pseo_ai, free.
- **Graduate records with earnings:** confidential, held by the Census Bureau, open only to approved projects. Not obtained.

The repository holds no data.

## 8. How to run it
Python 3.11.11, pandas 2.2.3, numpy 1.26.4, openpyxl; statsmodels 0.14.6 for the test. From the folder `improved/`:

    sh code/fetch_inputs.sh inputs
    sh run_all.sh inputs out
    python3 test/run_tests.py

The download script was not run as a whole. The files were fetched one by one from the same addresses.

## 9. Files
- `code/`: the scripts, and `need.py`, which stops a script with a message when an input is absent. `run_all.sh`: runs them in order.
- `test/`: the test and its result.
- `out/`: results, checks and choices. Two result files that repeat the authors' values are not kept; `run_all.sh` writes them again (see `../README.md`).
- `inputs/SOURCES.tsv`: addresses and checksums of the inputs.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
