#!/bin/sh
# Fetch every input into <inputs folder>. About 3.4 GB. Usage: sh fetch_inputs.sh <inputs folder>
set -e
I="$1"; mkdir -p "$I/acs" "$I/public" "$I/authors"
B=https://www2.census.gov/programs-surveys
curl -sSf -o "$I/acs/pums_2022_5yr.zip" $B/acs/data/pums/2022/5-Year/csv_pus.zip
curl -sSf -o "$I/acs/pums_2023_1yr.zip" $B/acs/data/pums/2023/1-Year/csv_pus.zip
curl -sSf -o "$I/acs/pums_2024_1yr.zip" $B/acs/data/pums/2024/1-Year/csv_pus.zip
curl -sSf -o "$I/public/2018-occupation-code-list-and-crosswalk.xlsx" $B/demo/guidance/industry-occupation/2018-occupation-code-list-and-crosswalk.xlsx
curl -sSf -o "$I/public/occ_level.csv" https://raw.githubusercontent.com/openai/GPTs-are-GPTs/main/data/occ_level.csv
curl -sSfL -o "$I/authors/pseo_ai.zip" https://github.com/orrcody/pseo_ai/archive/0631aea017d3a51673b051e68face3a45867752a.zip
cd "$I/authors" && unzip -q -o pseo_ai.zip && rm -rf pseo_ai && mv pseo_ai-0631aea017d3a51673b051e68face3a45867752a pseo_ai
