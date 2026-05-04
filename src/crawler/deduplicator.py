import hashlib
from typing import Set

class Deduper:
    def __init__(self):
        self.url_hashes: Set[str] = set()
        self.content_hashes: Set[str] = set()

    def is_duplicate_url(self, url: str) -> bool:
        url_hash = hashlib.sha256(url.encode()).hexdigest()
        if url_hash in self.url_hashes:
            return True
        self.url_hashes.add(url_hash)
        return False

    def is_duplicate_content(self, content: str) -> bool:
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        if content_hash in self.content_hashes:
            return True
        self.content_hashes.add(content_hash)
        return False

    def add_url(self, url: str) -> None:
        self.url_hashes.add(hashlib.sha256(url.encode()).hexdigest())

    def add_content(self, content: str) -> None:
        self.content_hashes.add(hashlib.sha256(content.encode()).hexdigest())
