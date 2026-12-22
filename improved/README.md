# Improvement of "Graduating into Disruption: Labor Market Outcomes for AI-Exposed College Majors"

Python code, written from the paper of Orr, Tucker and Warren (Census Bureau working paper CES-26-56, September 2026). It
goes from public data to the paper's main result. The paper's graduate records are confidential, so the American Community
Survey stands in for them. The result is not a replication on the authors' data, and its earnings figure is not a test of theirs. Read [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md) first.

## Scripts
| Script | What it does |
|---|---|
| `code/fetch_inputs.sh` | Downloads every input (3.4 GB) |
| `code/03_acs_extract.py` | Keeps bachelor's holders aged 21 to 29 from the survey files, 2018 to 2024 |
| `code/00_acs_counts.py` | Compares the number of persons with the authors' counts |
| `code/01_averages.py` | Turns the authors' published coefficients into the averages the paper prints |
| `code/02_group_means.py` | Compares changes in the published group means with the published coefficients |
| `code/04_exposure.py` | Exposure of each major, and the deciles. `--grid` compares the readings the paper leaves open |
| `code/05_event_study.py` | Equation 1 on the survey, with every variant, and earnings on other samples |
| `code/06_authors_survey_figures.py` | Makes the authors' own figures from the survey again, to check our sample |
| `code/need.py` | Used by the scripts: stops with a message naming the file when an input or an argument is absent |
| `test/run_tests.py` | Tests on made-up persons, passed or failed only |

## How to run
Python 3.11 with pandas, numpy and openpyxl (statsmodels for the test). From this folder:

    sh code/fetch_inputs.sh inputs
    sh run_all.sh inputs out
    python3 test/run_tests.py

After the downloads the whole chain takes about four minutes. If an input is absent, the script stops and names the file.

## Input layout
- `inputs/acs/`: `pums_2022_5yr.zip`, `pums_2023_1yr.zip`, `pums_2024_1yr.zip` (public use person files of the Census Bureau)
- `inputs/public/`: `occ_level.csv` (occupation scores of Eloundou and others), `2018-occupation-code-list-and-crosswalk.xlsx`
- `inputs/authors/pseo_ai/`: the authors' repository, https://github.com/orrcody/pseo_ai

Addresses and checksums are in `inputs/SOURCES.tsv`. All inputs are public. The graduate records themselves can be reached only
through the Census Bureau's restricted access program.

## Results left out
The authors' repository states no licence, so nothing of theirs is kept here. `run_all.sh` writes two files that repeat their values and
that later steps read: `out/exposure.tsv` (their exposure and decile of each major, beside ours) and `out/group_means.tsv` (their group
means and coefficients, quarter by quarter). They are listed in `.gitignore`. `out/exposure_ours.tsv` is the same table with our columns only.
The comparison with the authors' count of persons (`out/acs_counts.tsv`) says whether the counts are equal and does not write their counts.
Numbers the paper prints, used as targets (`out/averages.tsv`, `out/authors_survey_figures.tsv`), are kept.

## Choices
`out/choices.tsv` lists each choice the paper leaves open, the options, the one taken and why.
