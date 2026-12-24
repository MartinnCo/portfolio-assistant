"""Scores the search on tests/eval_questions.yaml: hit@1, hit@3 and correct fallbacks."""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.intents import match_intent  # noqa: E402
from retrieval.search import Index  # noqa: E402


def matches(answer: dict, expected: list[str]) -> bool:
    label = f"{answer['title']} > {answer['section']}".lower()
    for want in expected:
        if want.startswith("/"):
            url = answer["url"]
            if url == want or ("#" not in want and url.split("#")[0] == want):
                return True
        elif want.lower() in label:
            return True
    return False


def evaluate(index: Index) -> dict:
    data = yaml.safe_load((ROOT / "tests" / "eval_questions.yaml").read_text("utf-8"))
    top1 = top3 = 0
    wrong = []
    for item in data["questions"]:
        answers = match_intent(item["q"]) or index.search(item["q"])
        hits = [matches(a, item["expect"]) for a in answers]
        top1 += hits[:1] == [True]
        top3 += any(hits)
        if hits[:1] != [True]:
            wrong.append((item["q"], any(hits), answers))
    answered = [q for q in data["off_topic"] if match_intent(q) or index.search(q)]
    total = len(data["questions"])
    return {
        "total": total,
        "hit1": top1 / total,
        "hit3": top3 / total,
        "wrong": wrong,
        "off_topic": len(data["off_topic"]),
        "answered": answered,
    }


def main() -> None:
    index = Index()
    result = evaluate(index)
    print(f"{result['total']} questions: hit@1 {result['hit1']:.0%}, hit@3 {result['hit3']:.0%}")
    print(f"off topic: {result['off_topic'] - len(result['answered'])}/{result['off_topic']} fell back")
    for question, in_top3, answers in result["wrong"]:
        print(f"\n{'2-3' if in_top3 else 'MISS'}  {question}  (cosine {index.rank(question)[1]:.2f})")
        for a in answers:
            print(f"      {a['title']} > {a['section']}")
    for question in result["answered"]:
        print(f"\nANSWERED OFF TOPIC  {question}  (cosine {index.rank(question)[1]:.2f})")


if __name__ == "__main__":
    main()
