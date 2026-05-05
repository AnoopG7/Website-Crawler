import time
import logging
from src.crawler.crawler import Crawler
from src.indexer.indexer import Indexer
from src.indexer.document_store import DocumentStore
from config.config import crawler_config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IncrementalCrawler:
    def __init__(self, stale_days: int = 7):
        self.stale_days = stale_days
        self.store = DocumentStore()

    def re_crawl_stale(self) -> list:
        """Re-crawl documents older than stale_days"""
        docs = self.store.get_all_documents()
        now = time.time()
        stale_docs = []
        for doc in docs:
            age_days = (now - doc["last_crawled"]) / 86400
            if age_days > self.stale_days:
                stale_docs.append((doc["url"], doc["doc_id"]))
        
        if not stale_docs:
            logger.info("No stale documents to re-crawl")
            return []
        
        logger.info(f"Found {len(stale_docs)} stale documents")
        
        # Create fresh crawler
        crawler = Crawler()
        
        # Add ONLY stale URLs to frontier
        for url, doc_id in stale_docs:
            crawler.frontier.add_url(url, priority=0)
        
        # Crawl only stale URLs (don't pass parameter, frontier already has URLs)
        new_docs = crawler.start_crawl()
        
        # Update index incrementally
        if new_docs:
            logger.info(f"Re-crawled {len(new_docs)} documents")
            indexer = Indexer()
            for doc in new_docs:
                indexer.incremental_index(doc)
        
        return new_docs
