"""Is a question about Huy at all? Runs before the search, which only knows how close texts are."""

import re

from .text import tokenize

ABOUT_HUY = re.compile(r"\b(he|him|his|huy)\b", re.I)
ABOUT_YOU = re.compile(r"\b(you|your)\b", re.I)
# "How do I become an analyst?" is about the visitor, even when it names a skill.
ABOUT_VISITOR = re.compile(r"\b(i|my)\b", re.I)
# Never published; the fallback gives his email instead.
PRIVATE = re.compile(
    r"\bphone number\b|\b(his|huy'?s|your) (phone|mobile|address)\b|\bsalary\b|\bhow old\b|\bmarried\b|\bgirlfriend\b"
    r"|\bwhere\b.*\b(live|lives|living|based|from)\s*\??\s*$"
    # Where he is now: "Does he live in ...?", "Is he in ...?", "Where is he?"
    r"|\b(he|huy|you) (still |now |currently )?(live|lives|living|based|located|reside|from)\b"
    r"|^\s*(is|are) (he|huy|you) (still |now |currently )?in (?!an? |the (team|office))"
    r"|^\s*where(?: is|'s| are) (he|huy|you)( now| currently| today)?\s*\??\s*$",
    re.I,
)
FAVOUR = re.compile(r"\bfor me\b", re.I)
# "What is machine learning?" asks for a definition, not for his work.
DEFINITION = re.compile(r"\s*(what is|what are|what's|define|explain)\s+(\w+\s?){1,3}\??\s*", re.I)

# Work, skills, projects, education and contact. The caller adds page titles and tool names.
TOPICS = frozenset(
    tokenize(
        """experience work job career role responsibility employer client industry team
        skill tool stack technology dashboard report kpi analysis analytics sql python bi
        pipeline database lakehouse warehouse model forecasting gis
        project portfolio repository code progress
        education degree university certification certificate language
        contact email linkedin github hire
        assistant chatbot bot"""
    )
)


def is_related(question: str, site_words: set[str], titles: list[set[str]]) -> bool:
    if ABOUT_HUY.search(question):
        return True
    if FAVOUR.search(question):
        return False
    if ABOUT_YOU.search(question):
        return True
    if ABOUT_VISITOR.search(question):
        return False
    if DEFINITION.fullmatch(question):
        # "What is Semantic Studio?" does name his work: every word is in one page title.
        asked = set(tokenize(question))
        return len(asked) > 1 and any(asked <= title for title in titles)
    return bool(set(tokenize(question)) & (TOPICS | site_words))
