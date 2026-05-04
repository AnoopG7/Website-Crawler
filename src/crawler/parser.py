from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import Dict, List
import re

class ContentParser:
    def parse(self, html_content: str, base_url: str) -> Dict:
        soup = BeautifulSoup(html_content, "lxml")
        
        for element in soup(["script", "style", "meta", "link"]):
            element.decompose()
        
        title = self._extract_title(soup)
        text = self._extract_text(soup)
        links = self._extract_links(soup, base_url)
        metadata = self._extract_metadata(soup)
        
        return {
            "title": title,
            "content": text,
            "links": links,
            "metadata": metadata,
            "base_url": base_url
        }

    def _extract_title(self, soup: BeautifulSoup) -> str:
        if soup.title:
            return soup.title.string.strip()
        h1 = soup.find("h1")
        return h1.get_text().strip() if h1 else "No Title"

    def _extract_text(self, soup: BeautifulSoup) -> str:
        return soup.get_text(separator=" ", strip=True)

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        links = set()
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href or href.startswith(("#", "javascript:", "mailto:")):
                continue
            absolute_url = urljoin(base_url, href)
            parsed = urlparse(absolute_url)
            if parsed.scheme in ("http", "https"):
                normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                if parsed.query:
                    normalized += f"?{parsed.query}"
                links.add(normalized)
        return list(links)

    def _extract_metadata(self, soup: BeautifulSoup) -> Dict:
        metadata = {}
        desc = soup.find("meta", attrs={"name": "description"})
        if desc:
            metadata["description"] = desc.get("content", "")
        keywords = soup.find("meta", attrs={"name": "keywords"})
        if keywords:
            metadata["keywords"] = keywords.get("content", "")
        return metadata
