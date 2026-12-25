"""Hybrid search: BM25 for exact words, static embeddings for meaning, merged by rank."""

import json
import re
from pathlib import Path

import numpy as np
from model2vec import StaticModel
from rank_bm25 import BM25Okapi

from .everyday import about_someone_else, as_huy, named_sections
from .relevance import PRIVATE, is_related
from .text import WORD, expand, tokenize

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "kb" / "build"
MODEL = ROOT / "models" / "potion-base-8M"

# Low, because there are only about a hundred chunks; exact words count more than closeness.
RRF_K = 10
KEYWORD_WEIGHT = 1.5
# Extra times the title, employer and section count in the keyword search.
HEADING_WEIGHT = 2
EXCERPT_SENTENCES = 3
MAX_EXCERPT_CHARS = 600
# "What did he do at ..." wants the work itself, not the takeaways.
BROAD = re.compile(r"\b(what (did|does|has) .+ (do|done|build|built)|tell me about)\b", re.I)
SUMMARY_SECTIONS = {"Overview", "My role", "What I built"}
SUMMARY_WEIGHT = 1.3


def heading(chunk: dict) -> str:
    return ". ".join(filter(None, [chunk["title"], chunk["about"], chunk["section"]]))


def embed_text(chunk: dict) -> str:
    return ". ".join([heading(chunk), *chunk["sentences"]])


def keyword_tokens(chunk: dict) -> list[str]:
    return tokenize(embed_text(chunk)) + tokenize(heading(chunk)) * HEADING_WEIGHT


def load_model() -> StaticModel:
    return StaticModel.from_pretrained(str(MODEL))


def encode(model: StaticModel, texts: list[str]) -> np.ndarray:
    vectors = np.asarray(model.encode(texts), dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)


class Index:
    # Best cosine below LOW is off topic, above HIGH is on topic; in between one shared word decides.
    LOW = 0.30
    HIGH = 0.45

    def __init__(self, build: Path = BUILD):
        self.chunks = json.loads((build / "chunks.json").read_text("utf-8"))
        self.vectors = np.load(build / "vectors.npy")
        self.model = load_model()
        self.summary = np.array([c["section"] in SUMMARY_SECTIONS for c in self.chunks])
        tools = [s for c in self.chunks for s in c["sentences"] if s.startswith("Tools: ")]
        names = [c["title"] for c in self.chunks] + tools
        self.site_words = {t for name in names for t in tokenize(name)}
        self.titles = [set(tokenize(title)) for title in {c["title"] for c in self.chunks}]
        self.by_section = {(c["title"], c["section"]): c for c in reversed(self.chunks)}
        self.bm25 = BM25Okapi([keyword_tokens(c) for c in self.chunks])

    def rank(self, question: str) -> tuple[list[int], float, float]:
        """Chunk ids best first, with the best cosine and best BM25 score."""
        cosine = self.vectors @ encode(self.model, [question])[0]
        keyword = np.asarray(self.bm25.get_scores(expand(tokenize(question))))
        fused = np.zeros(len(self.chunks))
        for scores, weight in ((cosine, 1), (keyword, KEYWORD_WEIGHT)):
            order = np.argsort(-scores, kind="stable")
            for place, i in enumerate(order):
                if scores[i] > 0:
                    fused[i] += weight / (RRF_K + place + 1)
        if BROAD.search(question):
            fused[self.summary] *= SUMMARY_WEIGHT
        order = np.argsort(-fused, kind="stable")
        return [int(i) for i in order], float(cosine.max()), float(keyword.max())

    def is_confident(self, question: str, cosine: float) -> bool:
        known = {t for t in expand(tokenize(question)) if t in self.bm25.idf and not t.isdigit()}
        return cosine >= self.HIGH or (cosine >= self.LOW and bool(known))

    def search(self, question: str, limit: int = 3) -> list[dict]:
        if about_someone_else(question) or PRIVATE.search(question):
            return []
        question = as_huy(question)
        if named := named_sections(question):
            return [self.answer(self.by_section[key], question) for key in named[:limit]]
        if not is_related(question, self.site_words, self.titles):
            return []
        order, cosine, _ = self.rank(question)
        if not self.is_confident(question, cosine):
            return []
        results, seen = [], set()
        for i in order:
            chunk = self.chunks[i]
            key = (chunk["title"], chunk["section"])
            if key not in seen:
                seen.add(key)
                results.append(self.answer(chunk, question))
            if len(results) == limit:
                break
        return results

    def answer(self, chunk: dict, question: str) -> dict:
        excerpt = self.excerpt(chunk["sentences"], question)
        asked = set(expand(tokenize(question)))
        return {
            "title": chunk["title"],
            "section": chunk["section"],
            "url": chunk["url"],
            "excerpt": excerpt,
            # Words of the excerpt that match the question, for the page to highlight.
            "matches": sorted({w for w in re.findall(WORD, excerpt) if set(tokenize(w)) & asked}),
        }

    def excerpt(self, sentences: list[str], question: str) -> str:
        """The run of whole sentences that shares most with the question."""
        words = set(expand(tokenize(question)))
        hits = [len(words & set(tokenize(s))) for s in sentences]
        starts = range(max(1, len(sentences) - EXCERPT_SENTENCES + 1))
        start = max(starts, key=lambda i: (sum(hits[i : i + EXCERPT_SENTENCES]), -i))
        picked = sentences[start : start + EXCERPT_SENTENCES]
        while len(picked) > 1 and len(" ".join(picked)) > MAX_EXCERPT_CHARS:
            picked.pop()
        return " ".join(picked)
