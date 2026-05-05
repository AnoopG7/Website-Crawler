from src.indexer.inverted_index import InvertedIndex
from src.indexer.document_store import DocumentStore

class Retriever:
    def __init__(self):
        self.index = InvertedIndex()
        self.store = DocumentStore()

    def retrieve(self, query_tokens: list) -> dict:
        if not query_tokens:
            return {}
        
        # Get doc sets for each token
        token_docs = []
        for token in query_tokens:
            entries = self.index.get_documents(token)
            doc_ids = {entry["doc_id"] for entry in entries}
            if not doc_ids:  # If any token has no matches, return empty
                return {}
            token_docs.append((token, doc_ids))
        
        # AND logic: intersect all doc sets
        candidate_set = token_docs[0][1]  # Start with first token's docs
        for token, doc_ids in token_docs[1:]:
            candidate_set = candidate_set & doc_ids  # Intersection
            if not candidate_set:  # Early exit if no matches
                return {}
        
        # Build result dict with frequencies
        candidate_docs = {}
        for doc_id in candidate_set:
            total_freq = 0
            for token in query_tokens:
                entries = self.index.get_documents(token)
                for entry in entries:
                    if entry["doc_id"] == doc_id:
                        total_freq += entry["frequency"]
                        break
            candidate_docs[doc_id] = {"score": 0, "freq_sum": total_freq}
        
        return candidate_docs
