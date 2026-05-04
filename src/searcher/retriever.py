from src.indexer.inverted_index import InvertedIndex
from src.indexer.document_store import DocumentStore

class Retriever:
    def __init__(self):
        self.index = InvertedIndex()
        self.store = DocumentStore()

    def retrieve(self, query_tokens: list) -> dict:
        candidate_docs = {}
        for token in query_tokens:
            entries = self.index.get_documents(token)
            for entry in entries:
                doc_id = entry["doc_id"]
                if doc_id not in candidate_docs:
                    candidate_docs[doc_id] = {"score": 0, "freq_sum": 0}
                candidate_docs[doc_id]["freq_sum"] += entry["frequency"]
        return candidate_docs
