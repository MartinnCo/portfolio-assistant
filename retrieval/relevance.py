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
    # Where he might go. A place followed by "project" is the Auckland project, not a plan.
    r"|\b(he|his|huy|you|your)\b.*\b(mov(e|es|ing)|relocat\w+|e?migrat\w+|settl(e|es|ing)|visa|residency|nationality)\b"
    r"|\b(will|would|can|could|does|is|are|do|plans?|planning|wants?|going|why)\b.*\b(he|huy|you)\b.*\b(in|to|for|near)\b.*"
    r"\b(new zealand|nz|auckland|hamilton|wellington|christchurch|hanoi|vietnam|australia|sydney|melbourne)\b(?! (urban |growth )?(project|geolakehouse|lakehouse|model|forecast|map|data))"
    r"|\b(been to|visit(ed)?|work(ed)? in|stud(y|ied) in) (new zealand|nz|auckland|hamilton)\b|\bnew zealander\b"
    r"|\bwhere (will|would) (he|huy|you) (be|go|end up)\b"
    r"|\b(new zealand|nz|auckland|hanoi|vietnam)[- ]based\b|\bhis (home|hometown|city|country)\b"
    r"|^\s*where(?: is|'s| are) (he|huy|you)( now| currently| today)?\s*\??\s*$"
    r"|\b(what|which) (city|town|country|time ?zone) (is|are|does|do) (he|huy|you)\b"
    r"|\b(he|huy|you)\b.*\b(resident|citizen(ship)?|immigra\w+)\b"
    r"|\b(he|huy|you)\b.*\b(wants?|plans?|planning|hop(es?|ing)|intends?|going|like) to (live|stay|remain)\b"
    r"|\b(can|could|will|would|does|do|is|are)\b.*\b(he|huy|you)\b.*\b(on[- ]?site|in person)\b(?! at (sdi|minth|viettel))"
    r"|\bhow much (does|do|did|is|are|would|will) (he|huy|you) (earn|make|charge|cost|paid|get paid)\b"
    r"|\b(his|huy'?s|your) (hourly|daily|day) rate\b|\bsponsor(ship|ed|ing)?\b",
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
        # "What is Semantic Studio?" and "What is the Auckland project?" do name his work:
        # every other word is in one page title.
        asked = set(tokenize(question))
        return len(asked) > 1 and any(asked - {"project"} <= title for title in titles)
    return bool(set(tokenize(question)) & (TOPICS | site_words))
