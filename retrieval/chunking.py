"""Turns kb/source/**/*.md into chunks that keep their page title and section."""

import re
from pathlib import Path

from .text import split_sentences

MAX_WORDS = 160
OVERLAP_SENTENCES = 1


def slug(heading: str) -> str:
    """Same anchor Astro gives a Markdown heading."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def parse(path: Path) -> dict:
    head, body = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text("utf-8"), re.S).groups()
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    sections, name, lines = [], "", []
    for line in body.splitlines() + ["## "]:
        if line.startswith("## "):
            if "".join(lines).strip():
                sections.append((name, "\n".join(lines).strip()))
            name, lines = line[3:].strip(), []
        else:
            lines.append(line)
    return {**meta, "sections": sections}


def chunk_page(page: dict) -> list[dict]:
    chunks = []
    anchors = page.get("anchors") == "yes"
    for section, text in page["sections"]:
        url = page["url"]
        if anchors and section != "Overview":
            url += "#" + slug(section)
        group: list[str] = []
        for sentence in split_sentences(text) + [None]:
            words = sum(len(s.split()) for s in group)
            if group and (sentence is None or words + len(sentence.split()) > MAX_WORDS):
                chunks.append(
                    {
                        "title": page["title"],
                        # Searched but not shown: the employer, which sections rarely repeat.
                        "about": page.get("about", ""),
                        "section": section,
                        "url": url,
                        "sentences": group,
                    }
                )
                group = group[-OVERLAP_SENTENCES:]
            if sentence is not None:
                group = group + [sentence]
    return chunks


def load_chunks(source: Path) -> list[dict]:
    return [c for p in sorted(source.rglob("*.md")) for c in chunk_page(parse(p))]
