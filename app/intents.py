"""Fixed replies for greetings, contact questions and "what can you answer?"."""

import re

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
    (r"(hi|hello|hey|good (morning|afternoon|evening))( there| huy)?", _GREETING),
    (r"(help|what can (you|i) (answer|do|ask)( you| me)?( about)?|who are you|what are you)", _HELP),
    (
        r"(contact|email|linkedin|github)"
        r"|.*\b(contact|reach|email|message|get in touch with|connect with)\b.*\b(him|huy|you)\b.*"
        r"|.*\b(his|huy'?s|your) (e-?mail|linkedin|github|contact)\b.*",
        _CONTACT,
    ),
]


def match_intent(question: str) -> list[dict] | None:
    text = re.sub(r"\s+", " ", question.lower().replace("’", "'")).strip(" ?!.,")
    for pattern, answer in _INTENTS:
        if re.fullmatch(pattern, text):
            return [dict(answer)]
    return None
