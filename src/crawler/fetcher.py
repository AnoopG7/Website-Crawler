import requests
import time
from typing import Optional, Dict
from config.config import crawler_config

class PageFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.user_agent_index = 0

    def fetch(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        headers = {"User-Agent": self._get_next_user_agent()}
        for attempt in range(max_retries):
            try:
                response = self.session.get(
                    url,
                    headers=headers,
                    timeout=crawler_config.request_timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                return {
                    "url": url,
                    "status_code": response.status_code,
                    "content": response.text,
                    "headers": dict(response.headers),
                    "encoding": response.encoding
                }
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    return None
                time.sleep(2 ** attempt)
        return None

    def _get_next_user_agent(self) -> str:
        agent = crawler_config.user_agents[self.user_agent_index]
        self.user_agent_index = (self.user_agent_index + 1) % len(crawler_config.user_agents)
        return agent
