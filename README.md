# Improvement of "Graduating into Disruption: Labor Market Outcomes for AI-Exposed College Majors" (Orr, Tucker and Warren)

Census Bureau Center for Economic Studies working paper CES-26-56, September 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from public data to the paper's main result, with the American Community Survey standing in for the confidential
graduate records. Everything is in `improved/`. It holds none of the authors' materials and no input data. The result misses the paper's
number and is not a replication on the authors' data.

## Where to get the original materials

- **The paper**: https://www.census.gov/library/working-papers/2026/adrm/CES-WP-26-56.html
- **The authors' files** (13 workbooks of results cleared by the Census Bureau, a file of exposure scores by major, a file of work-from-home
  rates, figures; no code; no licence stated): https://github.com/orrcody/pseo_ai, commit 0631aea017d3a51673b051e68face3a45867752a. The scripts read
  them from `improved/inputs/authors/pseo_ai/`. `improved/code/fetch_inputs.sh` downloads them.
- **American Community Survey public use person files**, 2022 five-year, 2023 and 2024 one-year (Census Bureau, free):
  https://www2.census.gov/programs-surveys/acs/data/pums/
- **Occupation scores** of Eloundou and others (public): https://github.com/openai/GPTs-are-GPTs, file `data/occ_level.csv`.
- **2018 Census occupation code list and crosswalk** (public): https://www2.census.gov/programs-surveys/demo/guidance/industry-occupation/2018-occupation-code-list-and-crosswalk.xlsx
- **The graduate records themselves** (with earnings in the first job): confidential, open only to approved projects through the Census Bureau's
  restricted access program. Not obtained.

Exact addresses and checksums: `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with pandas, numpy and openpyxl (statsmodels for the test). From `improved/`:

    sh code/fetch_inputs.sh inputs       # 3.4 GB
    sh run_all.sh inputs out             # about four minutes
    python3 test/run_tests.py            # made-up persons

Each script stops with a message naming the file when an input is absent. Two result files that repeat the authors' values are not kept in
this repository and are written again by `run_all.sh` (see `improved/README.md`).
