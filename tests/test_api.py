import logging

import pytest

from app import create_app
from app.limits import RateLimiter

SITE = "https://martinnco.github.io"


def ask(client, q, **headers):
    return client.post("/api/ask", json={"q": q}, headers={"Origin": SITE, **headers})


def test_answers_have_excerpt_and_link(client):
    body = ask(client, "What did he do at SDI?").get_json()
    assert body["fallback"] is False
    assert 1 <= len(body["answers"]) <= 3
    for answer in body["answers"]:
        assert set(answer) == {"title", "section", "url", "excerpt", "matches"}
        assert all(word in answer["excerpt"] for word in answer["matches"])
        assert answer["url"].startswith(SITE + "/")
        assert answer["excerpt"]


def test_fallback(client):
    for _ in range(2):
        body = ask(client, "How do I bake sourdough bread?").get_json()
    assert body["fallback"] is True
    assert body["answers"][0]["url"] == SITE + "/#contact"
    assert body["suggestions"]
    assert "couldn't find" in body["answers"][0]["excerpt"]


@pytest.mark.parametrize(
    ("q", "title"),
    [
        ("Hi!", "Hello"),
        ("How can I contact him?", "Contact Huy"),
        ("what's his email", "Contact Huy"),
        ("How can I reach Martin?", "Contact Huy"),
        ("What can you answer?", "What you can ask"),
        ("Thanks!", "Thanks"),
        ("Anh ấy làm gì?", "English only"),
    ],
)
def test_intents(client, q, title):
    assert ask(client, q).get_json()["answers"][0]["title"] == title


def test_cors_allows_only_the_site(client):
    origin = "Access-Control-Allow-Origin"
    assert ask(client, "hi").headers[origin] == SITE
    for bad in ("https://evil.example", "http://localhost:4321", SITE + ".evil.example"):
        response = ask(client, "hi", Origin=bad)
        assert response.status_code == 403
        assert origin not in response.headers
    preflight = client.options("/api/ask", headers={"Origin": SITE})
    assert preflight.status_code == 200
    assert preflight.headers[origin] == SITE


def test_localhost_only_in_dev(index, monkeypatch):
    monkeypatch.setenv("ASSISTANT_DEV", "1")
    client = create_app(index).test_client()
    assert ask(client, "hi", Origin="http://localhost:4321").status_code == 200


@pytest.mark.parametrize(
    ("kwargs", "status"),
    [
        ({"json": {"q": "x" * 301}}, 400),
        ({"json": {"q": "x" * 300}}, 200),
        ({"json": {"q": "   "}}, 400),
        ({"json": {"q": 5}}, 400),
        ({"json": ["q"]}, 400),
        ({"json": {}}, 400),
        ({"data": "q=hi"}, 415),
        ({"data": "{bad", "content_type": "application/json"}, 400),
        ({"json": {"q": "x" * 9000}}, 413),
    ],
)
def test_input_checks(client, kwargs, status):
    response = client.post("/api/ask", **kwargs)
    assert response.status_code == status
    assert response.is_json


def test_rate_limit_per_visitor(index, monkeypatch):
    monkeypatch.setenv("CLIENT_IP_HEADER", "X-Real-IP")
    client = create_app(index).test_client()
    codes = [ask(client, "hi", **{"X-Real-IP": "1.1.1.1"}).status_code for _ in range(11)]
    assert codes == [200] * 10 + [429]
    assert ask(client, "hi", **{"X-Real-IP": "2.2.2.2"}).status_code == 200


def test_rate_limit_ignores_untrusted_header(index):
    client = create_app(index).test_client()
    codes = [ask(client, "hi", **{"X-Real-IP": f"1.1.1.{i}"}).status_code for i in range(11)]
    assert codes[-1] == 429


def test_rate_limit_windows():
    now = [0.0]
    limiter = RateLimiter(per_minute=2, per_day=3, clock=lambda: now[0])
    assert [limiter.allow("a") for _ in range(3)] == [True, True, False]
    now[0] = 60
    assert limiter.allow("a")
    now[0] = 200
    assert not limiter.allow("a")
    now[0] = 24 * 3600 + 60
    assert limiter.allow("a")


def test_errors_are_plain_and_questions_never_logged(index, monkeypatch, caplog):
    def boom(question):
        raise RuntimeError(question)

    monkeypatch.setattr(index, "search", boom)
    client = create_app(index).test_client()
    with caplog.at_level(logging.DEBUG):
        response = ask(client, "secret zebra lakehouse")
    assert response.status_code == 500
    assert response.get_json() == {"error": "Internal Server Error"}
    assert "zebra" not in caplog.text
    assert response.headers["X-Content-Type-Options"] == "nosniff"
