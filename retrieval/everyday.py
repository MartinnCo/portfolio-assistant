"""Everyday questions about Huy as a person, answered from named sections.

"Who is he?" leaves the search no word to look for. Here filler words are dropped and the
words left over decide: none means a profile, "job" or "skills" means that topic, and any
other word ("What did he do at SDI?") hands the question to the search.
"""

import re

from .text import STOPWORDS

FAQ = "Frequently asked questions"
WHO = (FAQ, "Who is Huy Co?")
NOW = (FAQ, "What is Huy working on now?")
COMPANIES = (FAQ, "Which companies has Huy worked for?")
TEAM = (FAQ, "Has Huy led a team?")
CODE = (FAQ, "Where can I see Huy's code or GitHub repositories?")
OPEN = (FAQ, "Is Huy open to new roles?")
PROFILE = [WHO, NOW, ("About Huy", "Background")]

FILLER = STOPWORDS | set(
    """who whos whats please more exactly really kind sort type person guy man know want would like hi hello hey hold intro
    love learn hear say describe introduce introduction summary summarize summarise overview brief
    short quick give bit little something someone could should may might some also co name full real
    called same show see list bio profile story background himself yourself s m re ll d one
    does doing done""".split()
)
# Words that fit any topic but do not choose one.
EXTRA = set(
    """main key top core new recent latest all own personal professional work job jobs role roles
    tech use uses used using know good best great favourite favorite most years many much long
    download pdf get read view open have copy full make makes biggest greatest""".split()
)
# The first topic with a word in the question wins, if no unknown word is left.
TOPICS = [
    ("years long", [WHO, COMPANIES, NOW]),
    ("cv resume résumé", [("Work experience", "Where is Huy's CV?")]),
    (
        "project projects built build building made created",
        [(FAQ, "What projects has Huy built?"), (FAQ, "Which projects are still in progress?"), CODE],
    ),
    (
        "tool tools technology technologies software stack",
        [("Skills", "Tools"), ("Skills", "Data engineering"), ("Skills", "BI and analytics")],
    ),
    ("hire hireable candidate fit different special unique choose pick stand", [WHO, TEAM, OPEN]),
    ("open interested looking seeking available opportunities hiring", [OPEN, ("Availability and contact", "Open to roles")]),
    (
        "achievement achievements accomplishment accomplishments proud impact",
        [
            (
                "Work experience",
                "Viettel Solutions: data warehouse and master data platform, government ministry",
            ),
            TEAM,
            ("Work experience", "Operations Analyst, SDI Inc., Los Angeles, USA (Nov 2023 – Feb 2025)"),
        ],
    ),
    (
        "education degree study studied college university school graduate graduated major qualifications go",
        [
            (FAQ, "Where did Huy study?"),
            ("Education and study plans", "Next step: Master of Data Science"),
            (FAQ, "What certifications does Huy have?"),
        ],
    ),
    (
        "now current currently present today occupation profession title position living senior working work job role",
        [NOW, COMPANIES, TEAM],
    ),
    (
        "company companies employer employers experience experiences experienced career history last previous past before worked",
        [COMPANIES, NOW, (FAQ, "Which industries has Huy worked in?")],
    ),
    ("developer engineer scientist analyst manager data", PROFILE),
    (
        "skill skills strength strengths expertise good strong strongest best great talent talents abilities",
        [("Skills", "Business analysis"), ("Skills", "Data engineering"), ("Skills", "BI and analytics")],
    ),
]
_TOPICS = [(set(words.split()), sections) for words, sections in TOPICS]
# "data" and job titles stay out, so "data engineering experience" goes to the search.
_KNOWN = EXTRA.union(*(topic for topic, sections in _TOPICS if sections is not PROFILE))
_PAST = {"last", "before", "previous", "past", "worked", "experience", "experiences", "experienced", "career", "history"}

HIM = re.compile(r"\b(huy|he|him|his|this (?:guy|man|person|candidate))\b")
YOU = re.compile(r"\b(you|your|yourself)\b")
VISITOR = re.compile(r"\b(i|my|me)\b")
# "Who is Martin Scorsese?" is about someone else; "Who is Martin working for?" is not.
SOMEONE_ELSE = re.compile(
    r"(?:who|tell me about)\b.*\b(?:huy|martin) (?!co\b|martin\b|is\b|\w+ing\b)[a-z]+(?: [a-z]+)?"
)


def plain(question: str) -> str:
    """Lower case, straight quotes, single spaces, no closing punctuation."""
    return re.sub(r"\s+", " ", question.lower().replace("’", "'")).strip(" ?!.,")


def about_someone_else(question: str) -> bool:
    return bool(SOMEONE_ELSE.fullmatch(plain(question)))


def as_huy(question: str) -> str:
    """The same question with "Martin", his English name, read as Huy."""
    if about_someone_else(question):
        return question
    return re.sub(r"\bmartin\b", "Huy", question, flags=re.I)


def named_sections(question: str) -> list[tuple[str, str]]:
    text = plain(question)
    if re.fullmatch(r"(huy|anh ấy|anh ay) l[àa] ai", text):
        return PROFILE
    words = set(re.findall(r"[a-zé]+", re.sub(r"n't\b|'s\b", "", text)))
    named = HIM.search(text) or (YOU.search(text) and not VISITOR.search(re.sub(r"\btell me\b", "", text)))
    left = words - FILLER - {"guy", "man", "person"}
    if named and not left:
        return PROFILE
    # Without his name only a bare keyword counts: "skills", "work experience".
    if not named and len(text.split()) > 3:
        return []
    for topic, sections in _TOPICS:
        if left & topic and left <= topic | _KNOWN:
            # "What was his last job?" is about the past, "What is his job?" is not.
            return [COMPANIES, NOW] if sections[0] == NOW and left & _PAST else sections
    return []
