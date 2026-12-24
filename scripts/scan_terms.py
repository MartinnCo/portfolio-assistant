"""Stops a commit when a tracked file holds a banned term. Names the term by number only."""

import re
import subprocess
import sys
from pathlib import Path

from build_index import ROOT, TERMS, load_terms

# The model's public vocabulary lists ordinary words. This one file only, see README.
EXEMPT = re.compile(r"models/(?:[^/]+/)*tokenizer\.json")


def scan(root: Path, names: list[str], terms: list[re.Pattern]) -> list[str]:
    hits = []
    for name in names:
        if EXEMPT.fullmatch(name):
            continue
        try:
            text = (root / name).read_text("utf-8")
        except UnicodeDecodeError:
            continue  # binary
        hits += [f"{name}: banned term #{i}" for i, t in enumerate(terms, 1) if t.search(text)]
    return hits


def main() -> None:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
    names = [n for n in out.stdout.decode("utf-8").split("\0") if n]
    terms = load_terms(TERMS)
    if not terms:
        sys.exit("The banned-term list is empty.")
    if hits := scan(ROOT, names, terms):
        sys.exit("\n".join(hits))
    print(f"{len(names)} files, {len(terms)} terms, 0 hits")


if __name__ == "__main__":
    main()
