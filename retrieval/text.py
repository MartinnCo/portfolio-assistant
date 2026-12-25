"""Tokenising and sentence splitting shared by the index build and the search."""

import re

STOPWORDS = frozenset(
    """a about an and any are as at be been best by can did do does for from had has have
    he her him his how i in is it its me my of on or she so tell than that the their
    them there they this to today us was we were what when where which who why will with
    you your huy huy's""".split()
)

WORD = r"[A-Za-z0-9]+(?:[+#]+)?"

# Extra query words, so everyday wording finds the terms used on the site.
SYNONYMS = {
    "center": ("centre",),
    "telecom": ("telecommunication",),
    "purchasing": ("procurement", "buyer"),
    "present": ("current", "now"),
    "dashboard": ("power", "bi"),
    "job": ("experience", "role"),
    "career": ("experience", "role"),
    "current": ("now", "present"),
    "contact": ("email", "linkedin"),
    "reach": ("contact", "email"),
    "hire": ("open", "role", "contact"),
    "hiring": ("open", "role", "contact"),
    "available": ("open", "role"),
    "degree": ("education", "university"),
    "study": ("education", "master", "university"),
    "school": ("education", "university"),
    "college": ("education", "university"),
    "certificate": ("certification",),
    "certified": ("certification",),
    "chatbot": ("assistant",),
    "bot": ("assistant",),
    "resume": ("cv",),
    "ml": ("machine", "learning"),
    "ai": ("assistant", "mcp"),
    "etl": ("pipeline", "ingestion"),
    "map": ("gis", "spatial"),
    "geospatial": ("gis", "spatial"),
    "stock": ("portfolio", "risk"),
    "predict": ("forecast",),
    "prediction": ("forecast",),
}


def stem(word: str) -> str:
    """Drops plural and -ing/-ed endings; enough to match "forecasting" to "forecast"."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    for ending in ("ing", "ed"):
        if len(word) > len(ending) + 3 and word.endswith(ending):
            return word[: -len(ending)]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokenize(text: str) -> list[str]:
    words = re.findall(WORD, text.lower().replace("’", "'"))
    return [stem(w) for w in words if w not in STOPWORDS]


_SYNONYMS = {stem(k): tuple(stem(w) for w in v) for k, v in SYNONYMS.items()}


def expand(tokens: list[str]) -> list[str]:
    extra = [w for t in tokens for w in _SYNONYMS.get(t, ()) if w not in tokens]
    return tokens + extra


def split_sentences(text: str) -> list[str]:
    """One item per sentence; a list item or line never merges with the next one."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9“\"(])", line)
            out += [p for p in parts if p]
    return out
