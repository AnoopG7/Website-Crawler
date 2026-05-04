import math
from src.indexer.inverted_index import InvertedIndex
from src.indexer.document_store import DocumentStore

class TFIDFScorer:
    def __init__(self):
        self.index = InvertedIndex()
        self.store = DocumentStore()

    def score(self, doc_id: int, query_tokens: list) -> float:
        total_docs = self.store.get_total_docs()
        if total_docs == 0:
            return 0.0
        score = 0.0
        for token in query_tokens:
            entries = self.index.get_documents(token)
            doc_entry = next((e for e in entries if e["doc_id"] == doc_id), None)
            if not doc_entry:
                continue
            tf = doc_entry["frequency"]
            docs_with_term = len(entries)
            idf = math.log(total_docs / (docs_with_term + 1))
            score += tf * idf
        return score
