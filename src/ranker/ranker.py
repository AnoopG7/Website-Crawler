from src.ranker.tfidf import TFIDFScorer
from src.ranker.pagerank import PageRankScorer
from src.ranker.freshness import FreshnessScorer
from config.config import ranking_config

class Ranker:
    def __init__(self):
        self.tfidf = TFIDFScorer()
        self.pagerank = PageRankScorer()
        self.freshness = FreshnessScorer()
        self.pagerank_computed = False

    def ensure_pagerank_computed(self):
        """Compute PageRank only when needed, not on every init"""
        if not self.pagerank_computed:
            self.pagerank.compute()
            self.pagerank_computed = True

    def rank(self, candidates: dict, query_tokens: list) -> list:
        self.ensure_pagerank_computed()  # Compute only on first use
        scored = []
        for doc_id, data in candidates.items():
            tfidf_score = self.tfidf.score(doc_id, query_tokens)
            pr_score = self.pagerank.get_score(doc_id)
            fresh_score = self.freshness.score(doc_id)
            final = (ranking_config.tfidf_weight * tfidf_score +
                     ranking_config.pagerank_weight * pr_score +
                     ranking_config.freshness_weight * fresh_score)
            scored.append((doc_id, final))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
