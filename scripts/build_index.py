"""Builds kb/build/ from kb/source/. Stops if the text holds a banned term or a phone number."""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from retrieval.chunking import load_chunks  # noqa: E402
from retrieval.search import BUILD, embed_text, encode, load_model  # noqa: E402

TERMS = ROOT.parent / "Portfolio Website" / ".private" / "terms.txt"
PHONE = re.compile(r"(?<![\w/-])\+?\(?\d(?:[\s().-]{0,2}\d){8,14}(?![\w-])")


def load_terms(path: Path) -> list[re.Pattern]:
    words = [w.strip() for w in path.read_text("utf-8").splitlines()]
    words = [w for w in words if w and not w.startswith("#")]
    # Short terms match whole words only.
    return [
        re.compile(rf"(?<!\w){re.escape(w)}(?!\w)" if len(w) < 4 else re.escape(w), re.I)
        for w in words
    ]


def problems(source: Path, terms: list[re.Pattern]) -> list[str]:
    """Files that must not be published. Names the term by number, never by text."""
    found = []
    for path in sorted(source.rglob("*.md")):
        text = path.read_text("utf-8")
        found += [f"{path.name}: banned term #{i}" for i, t in enumerate(terms, 1) if t.search(text)]
        if PHONE.search(text):
            found.append(f"{path.name}: looks like a phone number")
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", type=Path, default=TERMS, help="list of banned terms")
    args = parser.parse_args()
    if not args.terms.is_file():
        sys.exit(f"Banned-term list not found: {args.terms.name}. Pass --terms.")
    source = ROOT / "kb" / "source"
    if found := problems(source, load_terms(args.terms)):
        sys.exit("Build stopped:\n" + "\n".join(found))

    chunks = load_chunks(source)
    vectors = encode(load_model(), [embed_text(c) for c in chunks])
    BUILD.mkdir(parents=True, exist_ok=True)
    text = json.dumps(chunks, ensure_ascii=False, indent=1) + "\n"
    (BUILD / "chunks.json").write_text(text, "utf-8", newline="\n")
    np.save(BUILD / "vectors.npy", vectors)
    print(f"{len(chunks)} chunks, vectors {vectors.shape}")


if __name__ == "__main__":
    main()
