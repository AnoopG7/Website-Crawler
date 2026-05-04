import time
from src.crawler.crawler import Crawler
from src.indexer.indexer import Indexer
from src.indexer.document_store import DocumentStore
from config.config import crawler_config

class IncrementalCrawler:
    def __init__(self, stale_days: int = 7):
        self.stale_days = stale_days
        self.store = DocumentStore()

    def re_crawl_stale(self) -> list:
        """Re-crawl documents older than stale_days"""
        docs = self.store.get_all_documents()
        now = time.time()
        stale_urls = []
        for doc in docs:
            age_days = (now - doc["last_crawled"]) / 86400
            if age_days > self.stale_days:
                stale_urls.append(doc["url"])
        
        if stale_urls:
            crawler = Crawler()
            # Override frontier with stale URLs
            for url in stale_urls:
                crawler.frontier.add_url(url, priority=0)
            new_docs = crawler.start_crawl(stale_urls)
            indexer = Indexer()
            for doc in new_docs:
                indexer.incremental_index(doc)
            return new_docs
        return []
