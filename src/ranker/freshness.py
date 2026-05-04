import time
from src.indexer.document_store import DocumentStore

class FreshnessScorer:
    def __init__(self):
        self.store = DocumentStore()

    def score(self, doc_id: int) -> float:
        doc = self.store.get_document(doc_id)
        if not doc:
            return 0.0
        days_old = (time.time() - doc["last_crawled"]) / 86400
        if days_old <= 7:
            return 1.0
        elif days_old >= 30:
            return 0.5
        return 1.0 - (days_old - 7) * (0.5 / 23)
