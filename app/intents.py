"""Fixed replies for greetings, contact questions and "what can you answer?"."""

import re

from retrieval.everyday import as_huy, named_sections, plain

EMAIL = "huydcjobs@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/huy-c-36952316b/"
GITHUB = "https://github.com/MartinnCo"

SUGGESTIONS = [
    "What did Huy do on the government lakehouse?",
    "Has he used Power BI?",
    "What is he studying next?",
    "How can I contact him?",
    "What certifications does he hold?",
    "What did he do at SDI?",
    "Does he have machine learning experience?",
]

FALLBACK = {
    "title": "No match",
    "section": "",
    "url": "/#contact",
    "excerpt": "I couldn't find that in Huy's portfolio. Try asking about his experience, "
    f"projects or skills, or email him at {EMAIL}.",
}

_GREETING = {
    "title": "Hello",
    "section": "",
    "url": "/",
    "excerpt": "Hi! Ask me about Huy's experience, projects, skills or studies. "
    "I reply with excerpts from his portfolio.",
}
_THANKS = {
    "title": "Thanks",
    "section": "",
    "url": "/",
    "excerpt": "Any time! Ask me anything else about Huy's work, "
    f"or email him at {EMAIL}.",
}
_ENGLISH = {
    "title": "English only",
    "section": "",
    "url": "/",
    "excerpt": "I can only search in English for now. "
    'Try "Who is Huy?" or "What projects has he built?"',
}
_HELP = {
    "title": "What you can ask",
    "section": "",
    "url": "/",
    "excerpt": "I search Huy's portfolio and return the most relevant excerpts. "
    "Ask about his work experience, projects, tools, certifications, studies or how to contact him.",
}
_CONTACT = {
    "title": "Contact Huy",
    "section": "Contact",
    "url": "/#contact",
    "excerpt": f"Email {EMAIL}, or connect on LinkedIn at {LINKEDIN}. "
    f"His personal projects are on GitHub at {GITHUB}.",
}

_INTENTS = [
    (r"(hi|hello|hey|good (morning|afternoon|evening))( there| huy)?|how are you( doing)?( today)?", _GREETING),
    (
        r"(ok(ay)?|great|cool|nice|good|perfect|awesome)?,? ?(thanks|thank you|thx|cheers)"
        r"( a lot| so much| very much)?( huy)?|ok(ay)?|great|cool|nice|bye|goodbye|see you",
        _THANKS,
    ),
    (r"(help|what can (you|i) (answer|do|ask)( you| me)?( about)?|who are you|what are you)", _HELP),
    (
        r"(contact|email|linkedin|github)"
        r"|.*\b(contact|reach|email|message|get in touch with|connect with)\b.*\b(him|huy|you)\b.*"
        r"|.*\b(his|huy'?s|your) (e-?mail|linkedin|github|contact)\b.*",
        _CONTACT,
    ),
]

# Letters only Vietnamese uses, so "résumé" is still English.
VIETNAMESE = re.compile(r"[ăđơư\u1ea0-\u1ef9]")


def match_intent(question: str) -> list[dict] | None:
    text = plain(as_huy(question))
    for pattern, answer in _INTENTS:
        if re.fullmatch(pattern, text):
            return [answer]
    if VIETNAMESE.search(text) and not named_sections(text):
        return [_ENGLISH]
    return None
