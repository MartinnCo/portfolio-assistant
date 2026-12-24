"""Portfolio assistant API: finds excerpts from Huy's portfolio. No LLM, nothing stored."""

import os

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from retrieval.search import Index

from .intents import FALLBACK, SUGGESTIONS, match_intent
from .limits import RateLimiter

SITE = "https://martinnco.github.io"
MAX_QUESTION = 300


def create_app(index: Index | None = None, limiter: RateLimiter | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 4096
    index = index or Index()
    limiter = limiter or RateLimiter()
    origins = {SITE}
    if os.environ.get("ASSISTANT_DEV") == "1":
        origins.add("http://localhost:4321")
    # Behind a proxy REMOTE_ADDR is the proxy. Name the header the host itself sets
    # (X-Real-IP on PythonAnywhere); never trust one that visitors can fill in.
    ip_header = os.environ.get("CLIENT_IP_HEADER")

    def error(status: int, message: str):
        return jsonify(error=message), status

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Vary"] = "Origin"
        origin = request.headers.get("Origin")
        if origin in origins:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "POST"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            response.headers["Access-Control-Max-Age"] = "86400"
        return response

    @app.errorhandler(Exception)
    def failed(exc):
        if isinstance(exc, HTTPException):
            return error(exc.code or 500, exc.name)
        # The type only: a traceback or message could carry the question.
        app.logger.error("Unhandled %s", type(exc).__name__)
        return error(500, "Internal Server Error")

    @app.get("/health")
    def health():
        return jsonify(status="ok", chunks=len(index.chunks))

    @app.post("/api/ask")
    def ask():
        origin = request.headers.get("Origin")
        if origin and origin not in origins:
            return error(403, "Origin not allowed")
        client = (ip_header and request.headers.get(ip_header)) or request.remote_addr or ""
        if not limiter.allow(client):
            return error(429, "Too many questions, please try again later")
        if not request.is_json:
            return error(415, "Send JSON")
        body = request.get_json()
        question = body.get("q") if isinstance(body, dict) else None
        if not isinstance(question, str) or not question.strip():
            return error(400, "Field q must be a non-empty string")
        question = question.strip()
        if len(question) > MAX_QUESTION:
            return error(400, f"Questions can have at most {MAX_QUESTION} characters")

        answers = match_intent(question)
        if answers is None:
            answers = index.search(question)
        fallback = not answers
        if fallback:
            answers = [FALLBACK]
        # Copies: the fixed replies are shared between requests.
        answers = [{"matches": [], **a, "url": SITE + a["url"]} for a in answers]
        return jsonify(answers=answers, suggestions=SUGGESTIONS, fallback=fallback)

    return app
