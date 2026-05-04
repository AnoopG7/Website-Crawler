from src.indexer.document_store import DocumentStore
from config.config import ranking_config

class PageRankScorer:
    def __init__(self):
        self.store = DocumentStore()
        self.damping = ranking_config.pagerank_damping_factor
        self.iterations = ranking_config.max_pagerank_iterations
        self.pr_scores = {}

    def compute(self) -> None:
        docs = self.store.get_all_documents()
        N = len(docs)
        if N == 0:
            return
        initial = 1.0 / N
        self.pr_scores = {doc["doc_id"]: initial for doc in docs}
        for _ in range(self.iterations):
            new_scores = {}
            for doc in docs:
                doc_id = doc["doc_id"]
                incoming = self._get_incoming_links(doc_id)
                pr_sum = sum(self.pr_scores.get(ref, 0) / self._get_outgoing_count(ref) 
                           for ref in incoming if self._get_outgoing_count(ref) > 0)
                new_scores[doc_id] = (1 - self.damping) / N + self.damping * pr_sum
            self.pr_scores = new_scores

    def get_score(self, doc_id: int) -> float:
        return self.pr_scores.get(doc_id, 0.0)

    def _get_incoming_links(self, doc_id: int) -> list:
        return []

    def _get_outgoing_count(self, doc_id: int) -> int:
        return 1
