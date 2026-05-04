import logging
from src.crawler.url_frontier import URLFrontier
from src.crawler.robot_parser import RobotParser
from src.crawler.fetcher import PageFetcher
from src.crawler.parser import ContentParser
from src.crawler.deduplicator import Deduper
from config.config import crawler_config
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Crawler:
    def __init__(self):
        self.frontier = URLFrontier()
        self.robot_parser = RobotParser()
        self.fetcher = PageFetcher()
        self.parser = ContentParser()
        self.deduper = Deduper()
        self.pages_crawled = 0
        self.doc_counter = 0

    def start_crawl(self, seed_urls: list = None) -> list:
        seeds = seed_urls or crawler_config.seed_urls
        for url in seeds:
            self.frontier.add_url(url, priority=0)
        
        documents = []
        while not self.frontier.is_empty() and self.pages_crawled < crawler_config.max_pages:
            url = self.frontier.get_next_url()
            if self.deduper.is_duplicate_url(url):
                logger.debug(f"Skipping duplicate URL: {url}")
                continue
            if not self.robot_parser.can_fetch(url):
                logger.warning(f"Robots.txt disallows: {url}")
                self.frontier.mark_failed(url)
                continue
            if not self.frontier.can_fetch_domain(url, crawler_config.rate_limit_per_domain):
                logger.debug(f"Rate limited, requeueing: {url}")
                self.frontier.add_url(url, priority=0)
                continue
            
            self.frontier.update_domain_access(url)
            logger.info(f"Crawling ({self.pages_crawled + 1}/{crawler_config.max_pages}): {url}")
            raw_page = self.fetcher.fetch(url)
            if not raw_page:
                logger.error(f"Failed to fetch: {url}")
                self.frontier.mark_failed(url)
                continue
            
            if self.deduper.is_duplicate_content(raw_page["content"]):
                logger.debug(f"Duplicate content: {url}")
                continue
            
            parsed = self.parser.parse(raw_page["content"], url)
            doc = {
                "doc_id": self.doc_counter,
                "url": url,
                "title": parsed["title"],
                "content": parsed["content"],
                "metadata": parsed["metadata"],
                "links": parsed["links"],
                "last_crawled": time.time()
            }
            documents.append(doc)
            self.doc_counter += 1
            self.pages_crawled += 1
            self.deduper.add_url(url)
            self.deduper.add_content(raw_page["content"])
            self.frontier.mark_visited(url)
            logger.info(f"  -> Found {len(parsed['links'])} links")
            
            for link in parsed["links"]:
                if not self.deduper.is_duplicate_url(link):
                    self.frontier.add_url(link, priority=1)
        
        return documents
