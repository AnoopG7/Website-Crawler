# Web Search Engine

A scalable web search engine built for System Design coursework. Implements crawling, indexing, and ranking with TF-IDF scoring.

## Features

- **Web Crawling**: BFS crawler with robots.txt compliance, rate limiting, and deduplication
- **Inverted Index**: Term-based index with positions for fast lookup
- **TF-IDF Ranking**: Core relevance scoring with optional PageRank and freshness signals
- **Search API**: Flask REST endpoints for search, crawling, and autocomplete
- **Persistence**: SQLite document store, JSON index, and frontier state
- **Caching**: LRU cache for popular queries (<200ms latency)

## Quick Start

```bash
# 1. Create venv and install dependencies
python3 -m venv venv
./venv/bin/pip install -r requirements.txt

# 2. Start the API server
./venv/bin/python src/api/app.py

# 3. Crawl some pages (in another terminal)
curl -X POST http://localhost:5000/crawl \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://example.com"]}'

# 4. Search
curl "http://localhost:5000/search?q=example"
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/search?q=<query>&page=0` | GET | Search with pagination |
| `/crawl` | POST | Add seed URLs and trigger crawl |
| `/suggest?q=<prefix>` | GET | Autocomplete suggestions |
| `/status` | GET | Index statistics |

## Project Structure

```
src/
├── crawler/    # URL frontier, fetcher, parser, deduplicator
├── indexer/    # Tokenizer, inverted index, document store
├── searcher/   # Query processor, retriever, autocomplete
├── ranker/     # TF-IDF, PageRank, freshness scoring
└── api/        # Flask REST endpoints
```

## Testing

```bash
./venv/bin/pytest tests/ -v
```

## Configuration

Edit `config/config.py` to adjust:
- `max_pages`: Max pages to crawl (default: 1000)
- `max_depth`: Crawl depth (default: 3)
- `rate_limit_per_domain`: Seconds between requests (default: 1s)
- Ranking weights (TF-IDF, PageRank, freshness)
