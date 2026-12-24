"""Hybrid search: BM25 for exact words, static embeddings for meaning, merged by rank."""

import json
import re
from pathlib import Path

import numpy as np
from model2vec import StaticModel
from rank_bm25 import BM25Okapi

from .text import WORD, expand, tokenize

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "kb" / "build"
MODEL = ROOT / "models" / "potion-base-8M"

RRF_K = 60
# Extra times the title, employer and section count in the keyword search.
HEADING_WEIGHT = 2
EXCERPT_SENTENCES = 3
MAX_EXCERPT_CHARS = 600
# "What did he do at ..." wants the work itself, not the takeaways.
BROAD = re.compile(r"\b(what (did|does|has) .+ (do|done|build|built)|tell me about)\b", re.I)
MENTIONS_HUY = re.compile(r"\b(he|him|his|huy|you|your)\b", re.I)
ABOUT_VISITOR = re.compile(r"\b(i|my)\b", re.I)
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
    # Best cosine below LOW is off topic. Between LOW and HIGH a question about Huy needs
    # one word from the site; any other needs a word from a page or section heading and must not
    # be about the visitor, so "Which phone should I buy?" gets the fallback.
    LOW = 0.30
    HIGH = 0.45

    def __init__(self, build: Path = BUILD):
        self.chunks = json.loads((build / "chunks.json").read_text("utf-8"))
        self.vectors = np.load(build / "vectors.npy")
        self.model = load_model()
        self.summary = np.array([c["section"] in SUMMARY_SECTIONS for c in self.chunks])
        self.heading_words = {t for c in self.chunks for t in tokenize(heading(c))}
        self.bm25 = BM25Okapi([keyword_tokens(c) for c in self.chunks])

    def rank(self, question: str) -> tuple[list[int], float, float]:
        """Chunk ids best first, with the best cosine and best BM25 score."""
        cosine = self.vectors @ encode(self.model, [question])[0]
        keyword = np.asarray(self.bm25.get_scores(expand(tokenize(question))))
        fused = np.zeros(len(self.chunks))
        for scores in (cosine, keyword):
            order = np.argsort(-scores, kind="stable")
            for place, i in enumerate(order):
                if scores[i] > 0:
                    fused[i] += 1 / (RRF_K + place + 1)
        if BROAD.search(question):
            fused[self.summary] *= SUMMARY_WEIGHT
        order = np.argsort(-fused, kind="stable")
        return [int(i) for i in order], float(cosine.max()), float(keyword.max())

    def is_confident(self, question: str, cosine: float) -> bool:
        if cosine >= self.HIGH or cosine < self.LOW:
            return cosine >= self.HIGH
        words = {t for t in expand(tokenize(question)) if not t.isdigit()}
        if MENTIONS_HUY.search(question):
            return bool(words & self.bm25.idf.keys())
        return bool(words & self.heading_words) and not ABOUT_VISITOR.search(question)

    def search(self, question: str, limit: int = 3) -> list[dict]:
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
