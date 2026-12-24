"""In-memory rate limit per visitor address. Nothing is written to disk."""

import threading
import time
from collections import deque

MINUTE = 60
DAY = 24 * 3600


class RateLimiter:
    # shortcut: counts per process, move to a shared store if the app runs several workers.
    def __init__(self, per_minute: int = 10, per_day: int = 100, clock=time.monotonic):
        self.per_minute = per_minute
        self.per_day = per_day
        self.clock = clock
        self.hits: dict[str, deque] = {}
        self.lock = threading.Lock()
        self.swept = clock()

    def allow(self, client: str) -> bool:
        now = self.clock()
        with self.lock:
            if now - self.swept > MINUTE:
                self.swept = now
                self.hits = {k: v for k, v in self.hits.items() if now - v[-1] < DAY}
            times = self.hits.get(client, deque())
            while times and now - times[0] >= DAY:
                times.popleft()
            recent = sum(now - t < MINUTE for t in times)
            if recent >= self.per_minute or len(times) >= self.per_day:
                return False
            times.append(now)
            self.hits[client] = times
            return True
