import math
from src.indexer.document_store import DocumentStore
from config.config import ranking_config

class PageRankScorer:
    def __init__(self):
        self.store = DocumentStore()
        self.damping = ranking_config.pagerank_damping_factor
        self.iterations = ranking_config.max_pagerank_iterations
        self.pr_scores = {}
        self.link_graph = {}  # doc_id -> list of out_link doc_ids

    def compute(self) -> None:
        docs = self.store.get_all_documents()
        N = len(docs)
        if N == 0:
            return

        # Build link graph: map URLs to doc_ids
        url_to_doc = {doc["url"]: doc["doc_id"] for doc in docs}
        self.link_graph = {}
        for doc in docs:
            doc_id = doc["doc_id"]
            out_links = doc.get("links", [])
            self.link_graph[doc_id] = [
                url_to_doc[link] for link in out_links if link in url_to_doc
            ]

        # Initialize PageRank scores
        initial = 1.0 / N
        self.pr_scores = {doc["doc_id"]: initial for doc in docs}

        # Iterate
        for _ in range(self.iterations):
            new_scores = {}
            for doc in docs:
                doc_id = doc["doc_id"]
                # Find documents that link to this document
                incoming_docs = [
                    d for d in docs
                    if doc_id in self.link_graph.get(d["doc_id"], [])
                ]
                pr_sum = 0.0
                for ref_doc in incoming_docs:
                    ref_id = ref_doc["doc_id"]
                    out_count = len(self.link_graph.get(ref_id, []))
                    if out_count > 0:
                        pr_sum += self.pr_scores.get(ref_id, 0) / out_count
                new_scores[doc_id] = (1 - self.damping) / N + self.damping * pr_sum
            self.pr_scores = new_scores

    def get_score(self, doc_id: int) -> float:
        return self.pr_scores.get(doc_id, 0.0)
