from src.indexer.document_store import DocumentStore

class ResultFormatter:
    def __init__(self):
        self.store = DocumentStore()

    def format(self, doc_id: int, score: float) -> dict:
        doc = self.store.get_document(doc_id)
        if not doc:
            return {}
        snippet = doc["content"][:150] + "..." if len(doc["content"]) > 150 else doc["content"]
        return {
            "rank": 0,
            "doc_id": doc_id,
            "url": doc["url"],
            "title": doc["title"],
            "snippet": snippet,
            "score": round(score, 4),
            "last_crawled": doc["last_crawled"]
        }
