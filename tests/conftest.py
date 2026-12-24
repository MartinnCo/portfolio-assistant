import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from app import create_app  # noqa: E402
from app.limits import RateLimiter  # noqa: E402
from retrieval.search import Index  # noqa: E402

SITE = "https://martinnco.github.io"


@pytest.fixture(scope="session")
def index():
    return Index()


@pytest.fixture
def client(index):
    limiter = RateLimiter(per_minute=1000, per_day=1000)
    return create_app(index, limiter).test_client()
