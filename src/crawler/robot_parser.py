import time
from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from config.config import crawler_config

class RobotParser:
    def __init__(self):
        self.parsers: dict = {}
        self.last_check: dict = {}
        self.cache_duration = 3600  # 1 hour cache

    def can_fetch(self, url: str, user_agent: str = None) -> bool:
        if not crawler_config.respect_robots_txt:
            return True
        
        user_agent = user_agent or crawler_config.user_agents[0]
        domain = urlparse(url).netloc
        rp = self._get_parser(domain, url)
        return rp.can_fetch(user_agent, url) if rp else True

    def _get_parser(self, domain: str, url: str) -> Optional[RobotFileParser]:
        now = time.time()
        if domain in self.parsers:
            if now - self.last_check.get(domain, 0) < self.cache_duration:
                return self.parsers[domain]
        
        rp = RobotFileParser()
        robots_url = f"https://{domain}/robots.txt"
        try:
            rp.set_url(robots_url)
            rp.read()
            self.parsers[domain] = rp
            self.last_check[domain] = now
        except Exception:
            self.parsers[domain] = None
        return self.parsers[domain]

    def get_crawl_delay(self, url: str, user_agent: str = None) -> float:
        user_agent = user_agent or crawler_config.user_agents[0]
        domain = urlparse(url).netloc
        rp = self._get_parser(domain, url)
        if rp:
            delay = rp.crawl_delay(user_agent)
            return delay or crawler_config.rate_limit_per_domain
        return crawler_config.rate_limit_per_domain
