"""Stops a script with a plain message when an argument or an input file is absent."""
import os, sys

GET = "Fetch every input with: sh code/fetch_inputs.sh inputs   (addresses and checksums: inputs/SOURCES.tsv)"


def usage(doc, n):
    """Exit with the usage line of the script's docstring when fewer than n arguments (not counting --flags) are given."""
    if len([a for a in sys.argv[1:] if not a.startswith("--")]) < n:
        line = [l.strip() for l in doc.splitlines() if l.strip().startswith("python3")]
        sys.exit("Missing arguments.\nUsage: " + (line[0] if line else doc.splitlines()[0]))


def need(*paths, how=GET):
    """Exit with a message listing every path that does not exist."""
    gone = [p for p in paths if not os.path.exists(p)]
    if gone:
        sys.exit("Input missing, nothing was run:\n  " + "\n  ".join(gone) + "\n" + how)
