import os
from dataclasses import dataclass
from typing import List

@dataclass
class CrawlerConfig:
    seed_urls: List[str] = None
    max_pages: int = 1000
    max_depth: int = 3
    rate_limit_per_domain: float = 1.0  # seconds between requests to same domain
    respect_robots_txt: bool = True
    user_agents: List[str] = None
    request_timeout: int = 30  # seconds

    def __post_init__(self):
        if self.seed_urls is None:
            self.seed_urls = [
                "https://example.com",
                "https://www.wikipedia.org"
            ]
        if self.user_agents is None:
            self.user_agents = [
                "WebSearchEngine-Crawler/1.0",
                "Mozilla/5.0 (compatible; WebSearchEngine/1.0)"
            ]

@dataclass
class RankingConfig:
    tfidf_weight: float = 0.5
    pagerank_weight: float = 0.35
    freshness_weight: float = 0.15
    top_k_results: int = 10
    max_pagerank_iterations: int = 10
    pagerank_damping_factor: float = 0.85

@dataclass
class IndexConfig:
    index_path: str = "data/inverted_index.json"
    document_db_path: str = "data/documents.db"
    frontier_path: str = "data/frontier.json"
    use_stemming: bool = False

# Global config instances
crawler_config = CrawlerConfig()
ranking_config = RankingConfig()
index_config = IndexConfig()
