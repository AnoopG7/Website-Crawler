# Web Search Engine - Usage Guide

Complete guide on how to use the Web Search Engine system.

## Table of Contents
1. [Installation](#installation)
2. [Running the System](#running-the-system)
3. [Crawling Web Pages](#crawling-web-pages)
4. [Searching](#searching)
5. [API Endpoints](#api-endpoints)
6. [Configuration](#configuration)
7. [Testing](#testing)

---

## Installation

### Prerequisites
- Python 3.10+
- pip (Python package manager)

### Step-by-Step Setup

1. **Clone the repository** (once pushed to GitHub):
```bash
git clone <your-repo-url>
cd WebSearchEngine
```

2. **Create virtual environment**:
```bash
python3 -m venv venv
```

3. **Activate virtual environment**:
```bash
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

---

## Running the System

### Start the API Server

```bash
./venv/bin/python -m src.api.app
```

The server will start at `http://localhost:8080`

### Verify Installation

```bash
# Check system status
curl http://localhost:8080/status
```

Expected response:
```json
{
  "total_documents": 0,
  "total_terms": 0,
  "index_path": "data/inverted_index.json"
}
```

---

## Crawling Web Pages

### Method 1: Using the API

```bash
curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://example.com",
      "https://www.httpbin.org"
    ]
  }'
```

### Method 2: Using Python Script

```python
from src.crawler.crawler import Crawler
from src.indexer.indexer import Indexer

# Create crawler and crawl pages
crawler = Crawler()
docs = crawler.start_crawl([
    "https://example.com",
    "https://www.httpbin.org"
])

# Index the crawled documents
indexer = Indexer()
indexer.index_documents(docs)

print(f"Crawled and indexed {len(docs)} pages")
```

### Method 3: Using Seed URLs from Config

Edit `config/config.py` and modify `seed_urls`:
```python
seed_urls: List[str] = [
    "https://example.com",
    "https://en.wikipedia.org/wiki/Main_Page"
]
```

Then run:
```bash
./venv/bin/python -c "from src.crawler.crawler import Crawler; c = Crawler(); print(c.start_crawl())"
```

---

## Searching

### Basic Search (via API)

```bash
curl "http://localhost:8080/search?q=example"
```

Response:
```json
{
  "query": "example",
  "total_results": 1,
  "page": 0,
  "page_size": 10,
  "results": [
    {
      "rank": 1,
      "doc_id": 0,
      "url": "https://example.com",
      "title": "Example Domain",
      "snippet": "Example Domain This domain is for use in illustrative examples...",
      "score": 0.1339,
      "last_crawled": 1714800000.123
    }
  ]
}
```

### Search with Pagination

```bash
# Get page 0 (first 10 results)
curl "http://localhost:8080/search?q=example&page=0"

# Get page 1 (next 10 results)
curl "http://localhost:8080/search?q=example&page=1&page_size=5"
```

### Autocomplete/Suggestions

```bash
curl "http://localhost:8080/suggest?q=exa"
```

Response:
```json
{
  "query": "exa",
  "suggestions": ["example", "examples"]
}
```

### Using Python

```python
from src.searcher.searcher import Searcher

searcher = Searcher()

# Basic search
result = searcher.search("example")
print(f"Found {result['total_results']} results")

# With pagination
result = searcher.search("example", page=0, page_size=5)
for res in result["results"]:
    print(f"{res['rank']}. {res['title']} - {res['url']}")
```

---

## API Endpoints

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|-------------|
| `/search` | GET | Search for keywords | `q` (query), `page` (default: 0), `page_size` (default: 10) |
| `/crawl` | POST | Add seed URLs and crawl | JSON body: `{"urls": ["url1", "url2"]}` |
| `/suggest` | GET | Get query suggestions | `q` (prefix string) |
| `/status` | GET | Get system statistics | None |
| `/recrawl` | POST | Re-crawl stale pages | None (re-crawls pages older than 7 days) |

### Example API Usage with JavaScript

```javascript
// Search
fetch('http://localhost:8080/search?q=example')
  .then(res => res.json())
  .then(data => console.log(data));

// Get suggestions
fetch('http://localhost:8080/suggest?q=exa')
  .then(res => res.json())
  .then(data => console.log(data.suggestions));
```

---

## Configuration

Edit `config/config.py` to customize behavior:

### Crawler Settings
```python
class CrawlerConfig:
    max_pages: int = 1000          # Maximum pages to crawl
    max_depth: int = 3             # Maximum crawl depth
    rate_limit_per_domain: float = 1.0  # Seconds between requests
    respect_robots_txt: bool = True     # Honor robots.txt
```

### Ranking Weights
```python
class RankingConfig:
    tfidf_weight: float = 0.5      # TF-IDF importance
    pagerank_weight: float = 0.35   # PageRank importance
    freshness_weight: float = 0.15  # Freshness importance
```

### Index Settings
```python
class IndexConfig:
    index_path: str = "data/inverted_index.json"
    document_db_path: str = "data/documents.db"
    use_stemming: bool = False      # Use Porter Stemmer
```

---

## Testing

### Run All Tests
```bash
./venv/bin/pytest tests/ -v
```

### Run Specific Test File
```bash
./venv/bin/pytest tests/test_tokenizer.py -v
```

### Run Validation Script
```bash
./venv/bin/python validate.py
```

This will test all requirements from `ps.txt` and print a detailed report.

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'src'"
**Solution**: Make sure you're running from the project root directory.

### Issue: "sqlite3.OperationalError: unable to open database file"
**Solution**: The `data/` directory will be created automatically. If not, create it manually:
```bash
mkdir -p data
```

### Issue: Crawler returns 0 pages
**Cause**: The URL might be blocked by robots.txt.
**Solution**: Check logs or set `respect_robots_txt = False` in config (not recommended for production).

### Issue: Search returns 0 results
**Solution**: Make sure you've crawled pages first using the `/crawl` endpoint or the crawler script.

---

## Next Steps

1. Crawl more pages to build a larger index
2. Adjust ranking weights in `config/config.py`
3. Add more seed URLs for diverse content
4. Monitor performance with `/status` endpoint
5. Push to GitHub and share your web search engine!
