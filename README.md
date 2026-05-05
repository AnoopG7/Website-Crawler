# Web Search Engine

A complete web search engine built for System Design coursework. Implements crawling, indexing, ranking, and search with TF-IDF scoring.

[![Tests](https://img.shields.io/badge/tests-15%2F15%20passing-brightgreen)]()
[![Python](https://img.shields.io/badge/python-3.10+-blue)]()
[![Flask](https://img.shields.io/badge/flask-api-green)]()

---

## Features

- **Web Crawling**: BFS crawler with robots.txt compliance, rate limiting, and deduplication
- **Inverted Index**: Term-based index with positions for O(1) lookup
- **TF-IDF Ranking**: Core relevance scoring with optional PageRank and freshness signals
- **Search API**: Flask REST endpoints for search, crawling, and autocomplete
- **Persistence**: SQLite document store, JSON index, and frontier state
- **Performance**: LRU cache for popular queries (<1ms cached, <200ms requirement)
- **Pagination**: Support for paginated search results

---

## Quick Start (3 Steps)

```bash
# 1. Setup
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt

# 2. Start the API Server
./venv/bin/python -m src.api.app

# 3. Crawl some pages (in another terminal)
curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://example.com"]}'

# 4. Search
curl "http://localhost:8080/search?q=example"
```

---

## How to Run (Detailed)

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone & Setup Virtual Environment

```bash
# Clone the repository (after pushing to GitHub)
git clone <your-repo-url>
cd WebSearchEngine

# OR if you already have the files:
cd /Users/anoop/VSC/Sem-4/SystemDesign/WebSearchEngine
```

```bash
# Create virtual environment (DO NOT use global Python)
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
# Install all required packages (uses venv, not global)
pip install -r requirements.txt
```

Expected output:
```
Successfully installed beautifulsoup4-4.14.3 flask-3.1.3 nltk-3.9.4 requests-2.33.1 ...
```

### Step 3: Start the API Server

```bash
# Start Flask development server
./venv/bin/python -m src.api.app
```

Expected output:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:8080
```

### Step 4: Crawl Web Pages

Open a **new terminal** and run:

```bash
# Crawl example.com
curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://example.com"]}'
```

Expected response:
```json
{
  "status": "completed",
  "pages_crawled": 1,
  "message": "Index updated"
}
```

You can also crawl multiple pages:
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

### Step 5: Search!

```bash
# Basic search
curl "http://localhost:8080/search?q=example"
```

Expected response:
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

### Step 6: Try Other Features

```bash
# Get autocomplete suggestions
curl "http://localhost:8080/suggest?q=exa"

# Check system status
curl "http://localhost:8080/status"

# Re-crawl stale pages (older than 7 days)
curl -X POST http://localhost:8080/recrawl
```

---

## How to Run (Detailed)

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone & Setup Virtual Environment

```bash
# Clone the repository (after pushing to GitHub)
git clone <your-repo-url>
cd WebSearchEngine

# OR if you already have the files:
cd /Users/anoop/VSC/Sem-4/SystemDesign/WebSearchEngine
```

```bash
# Create virtual environment (DO NOT use global Python)
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
# Install all required packages (uses venv, not global)
pip install -r requirements.txt
```

Expected output:
```
Successfully installed beautifulsoup4-4.14.3 flask-3.1.3 nltk-3.9.4 requests-2.33.1 ...
```

### Step 3: Start the API Server

```bash
# Start Flask development server
./venv/bin/python -m src.api.app
```

Expected output:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:8080
```

### Step 4: Crawl Web Pages

Open a **new terminal** and run:

```bash
# Crawl example.com
curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://example.com"]}'
```

Expected response:
```json
{
  "status": "completed",
  "pages_crawled": 1,
  "message": "Index updated"
}
```

You can also crawl multiple pages:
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

### Step 5: Search!

```bash
# Basic search
curl "http://localhost:8080/search?q=example"
```

Expected response:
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

### Step 6: Try Other Features

```bash
# Get autocomplete suggestions
curl "http://localhost:8080/suggest?q=exa"

# Check system status
curl "http://localhost:8080/status"

# Re-crawl stale pages (older than 7 days)
curl -X POST http://localhost:8080/recrawl
```

---

## API Endpoints

Base URL: `http://localhost:8080`

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|-------------|
| `/search` | GET | Search for keywords | `q` (query), `page` (default: 0), `page_size` (default: 10) |
| `/crawl` | POST | Add seed URLs and crawl | JSON body: `{"urls": ["url1", "url2"]}` |
| `/suggest` | GET | Get query suggestions | `q` (prefix string) |
| `/status` | GET | Get system statistics | None |
| `/recrawl` | POST | Re-crawl stale pages | None |
| `/docs` | GET | Interactive API documentation | None |

---

## Running Tests

```bash
# Run all tests
./venv/bin/pytest tests/ -v

# Run validation script (tests all ps.txt requirements)
./venv/bin/python validate.py
```

Expected: `15 passed` and all requirements satisfied!

---

## Project Structure

```
WebSearchEngine/
├── src/
│   ├── crawler/        # Web crawling components
│   │   ├── url_frontier.py   # Priority queue with persistence
│   │   ├── robot_parser.py   # robots.txt compliance
│   │   ├── fetcher.py        # HTTP page fetching
│   │   ├── parser.py         # HTML content extraction
│   │   ├── deduplicator.py   # URL/content deduplication
│   │   └── crawler.py        # Main orchestrator (BFS)
│   ├── indexer/       # Indexing components
│   │   ├── tokenizer.py      # Text tokenization
│   │   ├── inverted_index.py # Term → documents mapping
│   │   ├── document_store.py # SQLite storage
│   │   └── indexer.py        # Indexing pipeline
│   ├── searcher/      # Search components
│   │   ├── query_processor.py # Query tokenization
│   │   ├── retriever.py      # Document retrieval
│   │   ├── searcher.py       # Main search logic
│   │   └── autocomplete.py   # Query suggestions
│   ├── ranker/        # Ranking components
│   │   ├── tfidf.py          # TF-IDF scoring (core)
│   │   ├── pagerank.py       # PageRank (optional)
│   │   ├── freshness.py      # Freshness scoring
│   │   ├── ranker.py         # Combined ranking
│   │   └── formatter.py      # Result formatting
│   └── api/            # Flask REST API
│       └── app.py            # Endpoints: /search, /crawl, etc.
├── config/
│   └── config.py      # Configuration (seed URLs, weights, etc.)
├── tests/              # Unit tests
├── data/               # Persisted data (frontier, index, SQLite)
├── docs/
│   ├── USAGE_GUIDE.md    # Detailed usage instructions
│   ├── ARCHITECTURE.md   # Component breakdown
│   ├── SYSTEM_DESIGN.md  # Requirements & design decisions
│   └── FLOW.md          # Detailed flow explanations
├── validate.py          # Requirements validation script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

---

## Configuration

Edit `config/config.py` to customize:

```python
# Crawler settings
max_pages: int = 1000          # Maximum pages to crawl
max_depth: int = 3             # Maximum crawl depth
rate_limit_per_domain: float = 1.0  # Seconds between requests
respect_robots_txt: bool = True    # Honor robots.txt

# Ranking weights
tfidf_weight: float = 0.5      # TF-IDF importance
pagerank_weight: float = 0.35   # PageRank importance
freshness_weight: float = 0.15  # Freshness importance
```

---

## Documentation

| Document | Description |
|----------|-------------|
| `README.md` | Quick start, API reference, and run instructions (this file) |
| `USAGE_GUIDE.md` | Step-by-step usage guide with examples |
| `ARCHITECTURE.md` | Component breakdown, diagrams, technology choices |
| `SYSTEM_DESIGN.md` | Requirements analysis, design decisions, trade-offs |
| `FLOW.md` | Detailed flow from crawl → search with examples |

---

## Push to GitHub

```bash
# Add all files
git add .

# Commit
git commit -m "feat: complete web search engine implementation"

# Add remote (create repo on GitHub first)
git remote add origin https://github.com/yourusername/WebSearchEngine.git

# Push
git push -u origin main
```

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'src'`
**Solution**: Always run from the project root directory (`/Users/anoop/VSC/Sem-4/SystemDesign/WebSearchEngine`)

### Issue: `sqlite3.OperationalError: unable to open database file`
**Solution**: The `data/` directory is created automatically. If not:
```bash
mkdir -p data
```

### Issue: Crawler returns 0 pages
**Cause**: URL might be blocked by robots.txt.
**Solution**: Check logs or use accessible URLs like `https://example.com`

### Issue: Search returns 0 results
**Solution**: Make sure you've crawled pages first using the `/crawl` endpoint.

---

## License

MIT License - Free to use for educational purposes.

---

## Author

Built for System Design coursework - Web Search Engine mini project.
