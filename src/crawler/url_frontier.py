import json
import heapq
import os
from collections import defaultdict
from typing import List, Tuple, Optional
from urllib.parse import urlparse
from config.config import index_config

class URLFrontier:
    def __init__(self, persist_path: str = None):
        self.persist_path = persist_path or index_config.frontier_path
        os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
        self.frontier: List[Tuple[int, int, str]] = []  # (priority, counter, url)
        self.visited: set = set()
        self.url_status: dict = {}  # url -> status (pending/crawled/failed)
        self.domain_last_access: dict = defaultdict(float)
        self.counter = 0
        self._load()

    def add_url(self, url: str, priority: int = 0) -> None:
        if url not in self.visited and url not in self.url_status:
            self.counter += 1
            heapq.heappush(self.frontier, (priority, self.counter, url))
            self.url_status[url] = "pending"

    def get_next_url(self) -> Optional[str]:
        while self.frontier:
            _, _, url = heapq.heappop(self.frontier)
            if url not in self.visited:
                return url
        return None

    def mark_visited(self, url: str, status: str = "crawled") -> None:
        self.visited.add(url)
        self.url_status[url] = status
        self._save()

    def mark_failed(self, url: str) -> None:
        self.url_status[url] = "failed"
        self._save()

    def can_fetch_domain(self, url: str, min_interval: float) -> bool:
        from time import time
        domain = urlparse(url).netloc
        last = self.domain_last_access.get(domain, 0)
        return (time() - last) >= min_interval

    def update_domain_access(self, url: str) -> None:
        from time import time
        domain = urlparse(url).netloc
        self.domain_last_access[domain] = time()

    def is_empty(self) -> bool:
        return len(self.frontier) == 0

    def size(self) -> int:
        return len(self.frontier)

    def _save(self) -> None:
        state = {
            "frontier": self.frontier,
            "visited": list(self.visited),
            "url_status": self.url_status,
            "domain_last_access": dict(self.domain_last_access),
            "counter": self.counter
        }
        with open(self.persist_path, "w") as f:
            json.dump(state, f)

    def _load(self) -> None:
        try:
            with open(self.persist_path, "r") as f:
                state = json.load(f)
            # Convert lists back to tuples for proper heapq comparison
            self.frontier = []
            for item in state.get("frontier", []):
                if len(item) == 3:
                    self.frontier.append((item[0], item[1], item[2]))
            heapq.heapify(self.frontier)  # Ensure proper heap property
            self.visited = set(state.get("visited", []))
            self.url_status = state.get("url_status", {})
            self.domain_last_access = defaultdict(float, state.get("domain_last_access", {}))
            self.counter = state.get("counter",0)
        except FileNotFoundError:
            pass
