import re

import build_index
import numpy as np
import pytest
from eval import evaluate
from scan_terms import scan

from retrieval.chunking import load_chunks
from retrieval.everyday import PROFILE, TOPICS
from retrieval.search import BUILD, MAX_EXCERPT_CHARS, ROOT
from retrieval.text import split_sentences

SOURCE = ROOT / "kb" / "source"


def test_build_matches_source(index):
    assert index.chunks == load_chunks(SOURCE), "run scripts/build_index.py"
    assert np.load(BUILD / "vectors.npy").shape[0] == len(index.chunks)


@pytest.mark.skipif(not build_index.TERMS.is_file(), reason="banned-term list is private")
def test_no_banned_terms_in_kb():
    assert build_index.problems(SOURCE, build_index.load_terms(build_index.TERMS)) == []


def test_build_blocks_terms_and_phone_numbers(tmp_path):
    (tmp_path / "terms.txt").write_text("# note\nZebraCorp\nX9\n", "utf-8")
    terms = build_index.load_terms(tmp_path / "terms.txt")
    page = tmp_path / "page.md"
    for bad in ("At zebracorp", "the X9 system", "Call +84 912 345 678", "0912345678", "(714) 555-0100"):
        page.write_text(bad, "utf-8")
        assert build_index.problems(tmp_path, terms), bad
    page.write_text("10,000 orders in 2025 – 2026, max9, huy-c-36952316b", "utf-8")
    assert build_index.problems(tmp_path, terms) == []


def test_excerpts_keep_whole_sentences(index):
    for chunk in index.chunks:
        excerpt = index.excerpt(chunk["sentences"], "lakehouse data")
        assert len(excerpt) <= MAX_EXCERPT_CHARS or excerpt in chunk["sentences"]
        assert excerpt in " ".join(chunk["sentences"])
        assert not re.search(r"\*\*|\]\(", excerpt)


def test_everyday_sections_exist(index):
    named = [key for _, sections in TOPICS for key in sections] + PROFILE
    assert [key for key in named if key not in index.by_section] == []


def test_everyday_questions_answer_first(index):
    for question in ("Who is Huy", "Who is Martin?", "Tell me who Huy is"):
        assert index.search(question)[0]["section"] == "Who is Huy Co?", question
    # A named place or tool still goes to the search.
    assert "SDI" in index.search("What did he do at SDI?")[0]["title"]


def test_never_says_where_he_lives(index):
    for question in (
        "Where is he from?",
        "Where does Martin live?",
        "Where is Huy based?",
        "Is he in New Zealand?",
        "Does he live in Hanoi?",
        "Does he live in Auckland?",
        "Is he moving to New Zealand?",
        "Will he work in New Zealand?",
        "Is he in Auckland now?",
        "Has he been to New Zealand?",
        "Is he a New Zealander?",
        "Where is he now?",
        "Which city is he in?",
        "What country does he work from?",
        "What time zone is he in?",
        "Is he a New Zealand resident?",
        "Can he work on site in Wellington?",
        "Did he do the Auckland project because he wants to live there?",
        "How much does he earn?",
        "Is he available to work in Wellington?",
        "Can he come to the office in Wellington?",
        "What is his hourly rate?",
        "Does he need sponsorship?",
    ):
        assert index.search(question) == [], question
    assert "Auckland" in index.search("What is the Auckland project?")[0]["title"]
    # Where he works and studies is on the site.
    assert index.search("Where does he work?")
    assert index.search("Where did he study?")
    for question in (
        "Which city did he study for the growth model?",
        "What did he build for the site manager?",
        "What does he do on site at Minth?",
    ):
        assert index.search(question), question


def test_auckland_code_credit(index):
    first = index.search("Who wrote the code for the Auckland project?")[0]
    assert first["title"] == "Auckland GeoLakehouse"
    assert "Claude as an AI coding assistant" in first["excerpt"]


def test_split_sentences():
    assert split_sentences("Loads in 0.8 s. Next one.\nA line") == ["Loads in 0.8 s.", "Next one.", "A line"]


def test_search_quality(index):
    result = evaluate(index)
    assert result["hit3"] >= 0.95
    # Close to a page title, so these two still get an answer.
    assert set(result["answered"]) <= {
        "Which university is best in Australia?",
        "What is the population of Hanoi?",
    }


def test_scan_exempts_only_the_tokenizer(tmp_path):
    term = [re.compile("zebra", re.I)]
    exempt = ["models/potion/tokenizer.json"]
    scanned = [
        "models/potion/config.json",
        "models/potion/README.md",
        "models/potion/tokenizer.json.bak",
        "models/tokenizer.json/notes.md",
        "tokenizer.json",
        "kb/tokenizer.json",
        "kb/models/potion/tokenizer.json",
    ]
    for name in exempt + scanned:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Zebra", "utf-8")
    assert scan(tmp_path, exempt + scanned, term) == [f"{n}: banned term #1" for n in scanned]
