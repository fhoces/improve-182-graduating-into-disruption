#!/bin/sh
# Run the whole chain. Usage: sh run_all.sh <inputs folder> <out folder>   (fetch the inputs first: code/fetch_inputs.sh)
set -e
if [ $# -lt 2 ]; then echo "Usage: sh run_all.sh <inputs folder> <out folder>" >&2; exit 1; fi
if [ ! -d "$1" ]; then echo "Input folder $1 not found. Fetch the inputs first: sh code/fetch_inputs.sh $1 (addresses in inputs/SOURCES.tsv)" >&2; exit 1; fi
C="$(cd "$(dirname "$0")" && pwd)/code"; I="$1"; O="$2"; mkdir -p "$O"
P="$I/authors/pseo_ai"; W="$P/disclosed_t13_data/CBDRB-FY26-CES011-11"
[ -f "$I/acs_young_graduates.csv.gz" ] || python3 "$C/03_acs_extract.py" "$I/acs" "$I/acs_young_graduates.csv.gz"
python3 "$C/00_acs_counts.py" "$I/acs_young_graduates.csv.gz" "$P/non_t13-26_data/acs_fod-wfh_y1224_a2129.csv" "$O/acs_counts.tsv"
python3 "$C/01_averages.py" "$W" "$O/averages.tsv"
python3 "$C/02_group_means.py" "$W" "$O/group_means.tsv"
python3 "$C/04_exposure.py" "$I" "$P" "$O" --grid
python3 "$C/04_exposure.py" "$I" "$P" "$O"
python3 -W ignore "$C/05_event_study.py" "$I/acs_young_graduates.csv.gz" "$O/exposure.tsv" "$O"
python3 "$C/06_authors_survey_figures.py" "$I/acs_young_graduates.csv.gz" "$O/exposure.tsv" "$O/authors_survey_figures.tsv"
