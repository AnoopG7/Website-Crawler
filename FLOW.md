# Web Search Engine - Complete Flow Explanation

This document explains exactly what happens when you run the web search engine, from crawling to searching.

---

## Table of Contents
1. [Initial Setup Flow](#1-initial-setup-flow)
2. [Crawling Flow](#2-crawling-flow)
3. [Indexing Flow](#3-indexing-flow)
4. [Search Flow](#4-search-flow)
5. [Ranking Flow](#5-ranking-flow)
6. [API Request Flow](#6-api-request-flow)

---

## 1. Initial Setup Flow

When you first run the system:

```
User runs: ./venv/bin/python -m src.api.app
                    ↓
            ┌───────────────────┐
            │   Flask App       │
            │   (__init__)      │
            └────────┬──────────┘
                     │
         ┌───────────┼───────────┐
         ▼           ▼           ▼
    ┌────────┐ ┌────────┐ ┌────────┐
    │Searcher│ │Auto-   │ │Crawler │
    │        │ │complete│ │        │
    └───┬───┘ └────────┘ └───┬────┘
        │                      │
        ▼                      ▼
    ┌────────┐          ┌──────────┐
    │Retriever│         │Frontier  │
    └───┬────┘          │(loads    │
        │               │state.json)│
        ▼               └──────────┘
    ┌────────┐
    │Inverted│
    │Index   │
    │(loads  │
    │index.json)
    └────────┘
```

**What happens**:
1. Flask app starts and creates `Searcher`, `Autocomplete` instances
2. `Searcher` initializes `Retriever` and `Ranker`
3. `Retriever` loads the inverted index from `data/inverted_index.json`
4. `URLFrontier` loads any saved state from `data/frontier.json`

---

## 2. Crawling Flow

When you call `POST /crawl` or run the crawler:

```
Step 1: Add seed URLs to frontier
┌─────────────────────────────────────────┐
│  User: POST /crawl {urls: [...] }      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│  Crawler.start_crawl(seed_urls)          │
│  - For each URL:                        │
│    frontier.add_url(url, priority=0)     │
└──────────────────────────────────────────┘

Step 2: Main crawling loop
┌──────────────────────────────────────────┐
│  while frontier not empty:                │
│    1. url = frontier.get_next_url()      │
│    2. Check deduplicator (URL hash)      │
│    3. Check robots.txt parser            │
│    4. Check rate limiter (1s/domain)    │
│    5. Fetch page (requests.get)          │
│    6. Check deduplicator (content hash)  │
│    7. Parse HTML (BeautifulSoup)         │
│    8. Extract: title, text, links       │
│    9. Save to document store (SQLite)    │
│    10. Add terms to inverted index       │
│    11. Add new links to frontier         │
│    12. Mark URL as visited               │
└──────────────────────────────────────────┘

Step 3: Detailed fetch and parse
┌──────────────────────────────────────────┐
│  PageFetcher.fetch(url)                  │
│    ↓                                     │
│  requests.get(url, headers, timeout=30)  │
│    ↓                                     │
│  Response: HTML content                  │
│    ↓                                     │
│  ContentParser.parse(html, base_url)     │
│    - BeautifulSoup(html, "lxml")         │
│    - Remove script/style tags            │
│    - Extract title (soup.title)          │
│    - Extract text (soup.get_text)        │
│    - Extract links (a[href] + normalize) │
│    ↓                                     │
│  Return: {title, content, links, ...}    │
└──────────────────────────────────────────┘
```

### Data Transformations During Crawling

**Raw HTML** → **Parsed Data** → **Indexed Data**

```html
<html>
  <head><title>Example</title></head>
  <body>
    <h1>Hello World</h1>
    <a href="/page2">Link</a>
  </body>
</html>
        ↓
{
  "title": "Example",
  "content": "Hello World",
  "links": ["https://example.com/page2"],
  "url": "https://example.com",
  "doc_id": 0
}
        ↓
Inverted Index:
{
  "hello": [{"doc_id": 0, "frequency": 1, "positions": [0]}],
  "world": [{"doc_id": 0, "frequency": 1, "positions": [1]}]
}

SQLite:
doc_id=0, url="...", title="Example", content="Hello World", ...
```

---

## 3. Indexing Flow

When documents are crawled and need to be indexed:

```
Step 1: Tokenization
┌──────────────────────────────────────────┐
│  Text: "Hello World from Python"         │
│    ↓                                     │
│  Tokenizer.tokenize(text)                │
│    1. Lowercase: "hello world from python"│
│    2. Split: ["hello", "world", "from", "python"]│
│    3. Remove stopwords: ["hello", "world", "python"]│
│    4. Optional: stem words               │
└──────────────────────────────────────────┘

Step 2: Inverted Index Update
┌──────────────────────────────────────────┐
│  InvertedIndex.add_document(doc_id, tokens)│
│    - Count term frequencies              │
│    - Record term positions              │
│    - For each term:                      │
│      index[term].append({               │
│        doc_id, frequency, positions     │
│      })                                  │
└──────────────────────────────────────────┘

Step 3: Persistence
┌──────────────────────────────────────────┐
│  InvertedIndex.save()                    │
│    - Serialize to JSON                  │
│    - Write to data/inverted_index.json  │
│                                          │
│  DocumentStore.add_document(doc)         │
│    - INSERT OR REPLACE INTO documents    │
│    - SQLite handles persistence         │
└──────────────────────────────────────────┘
```

---

## 4. Search Flow

When a user searches for "example":

```
User Query: "example"
        ↓
┌──────────────────────────────────────────┐
│  API: GET /search?q=example&page=0      │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│  Searcher.search(query="example", page=0)│
└──────────────┬───────────────────────────┘
               │
       ┌───────┴───────┐
       ▼               ▼
┌────────────┐   ┌────────────┐
│QueryProcess│   │  (cached?  │
│or          │   │  check)    │
└─────┬──────┘   └─────┬──────┘
      │                 │
      ▼                 ▼
┌─────────────────────────────────────┐
│ tokens = ["example"]                │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Retriever.retrieve(tokens)          │
│    For "example":                    │
│    - index.get_documents("example")  │
│    - Returns: [{doc_id:0, freq:1}] │
│    - Merge all tokens → candidates   │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Ranker.rank(candidates, tokens)    │
│    For each candidate doc:            │
│    - Compute TF-IDF score           │
│    - Get PageRank score (optional)   │
│    - Get Freshness score (optional)  │
│    - Combine: w1*TF-IDF + w2*PR...  │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Sort by score (descending)          │
│  Apply pagination (page, page_size) │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  ResultFormatter.format(doc_id)     │
│    - Get doc from SQLite             │
│    - Create snippet (first 150 chars)│
│    - Add metadata (title, url, ...) │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Return JSON response to user        │
│  {                                  │
│    "query": "example",               │
│    "total_results": 1,               │
│    "results": [{...}]                │
│  }                                  │
└─────────────────────────────────────┘
```

---

## 5. Ranking Flow

Detailed breakdown of how results are ranked:

```
Input: doc_id=0, query_tokens=["example"]
        ↓
┌──────────────────────────────────────────┐
│  TF-IDF Scorer                           │
│    ┌─────────────────────────────────┐   │
│    │ TF = freq in doc / total terms  │   │
│    │ Example: 1/100 = 0.01          │   │
│    └─────────────────────────────────┘   │
│    ┌─────────────────────────────────┐   │
│    │ IDF = log((N+1)/(df+1)) + 1    │   │
│    │ N = total docs = 10             │   │
│    │ df = docs with "example" = 3    │   │
│    │ IDF = log(11/4) + 1 ≈ 2.01    │   │
│    └─────────────────────────────────┘   │
│    ┌─────────────────────────────────┐   │
│    │ TF-IDF = 0.01 × 2.01 = 0.0201 │   │
│    └─────────────────────────────────┘   │
└───────────────┬──────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────┐
│  PageRank Scorer (optional)               │
│    - Precomputed PR scores               │
│    - PR(0) = 0.15 (example)            │
└───────────────┬──────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────┐
│  Freshness Scorer (optional)              │
│    - age = now - last_crawled            │
│    - < 7 days: 1.0                      │
│    - > 30 days: 0.5                     │
│    - Linear interpolation                │
└───────────────┬──────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────┐
│  Combined Score                          │
│    final = w1*TF-IDF + w2*PR + w3*Fresh │
│    = 0.5*0.0201 + 0.35*0.15 + 0.15*1.0│
│    = 0.01005 + 0.0525 + 0.15           │
│    = 0.21255                            │
└──────────────────────────────────────────┘
```

---

## 6. API Request Flow

### POST /crawl
```
Client → POST /crawl {"urls": [...]}
    ↓
API receives request
    ↓
Create Crawler instance
    ↓
Call crawler.start_crawl(urls)
    ↓
[BFS Crawling Loop - see Section 2]
    ↓
Create Indexer instance
    ↓
Call indexer.index_documents(docs)
    ↓
[Indexing Loop - see Section 3]
    ↓
Return {"status": "completed", "pages_crawled": N}
```

### GET /search
```
Client → GET /search?q=example&page=0
    ↓
API receives request
    ↓
Check LRU cache (functools.lru_cache)
    ↓
[Cache miss] Call searcher.search(query, page)
    ↓
[Search Flow - see Section 4]
    ↓
Store result in cache
    ↓
Return JSON response
```

### GET /suggest
```
Client → GET /suggest?q=exa
    ↓
API receives request
    ↓
Create Autocomplete instance
    ↓
Call autocomplete.suggest(prefix)
    ↓
Get all terms from InvertedIndex
    ↓
Filter terms starting with "exa"
    ↓
Return top 5 matches as JSON
```

---

## Complete End-to-End Example

Here's what happens when you run the full system:

```bash
# Step 1: Start the API
$ ./venv/bin/python -m src.api.app
 * Running on http://127.0.0.1:8080

# Step 2: Crawl some pages
$ curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://example.com"]}'
{"status": "completed", "pages_crawled": 1}

# What happened internally:
# 1. URL added to frontier
# 2. Crawler fetched https://example.com
# 3. Parser extracted title, content, links
# 4. Document stored in SQLite (doc_id=0)
# 5. Content tokenized: ["example", "domain", ...]
# 6. Inverted index updated with terms
# 7. Links added to frontier
# 8. URL marked as visited

# Step 3: Search for content
$ curl "http://localhost:8080/search?q=example"
{
  "query": "example",
  "total_results": 1,
  "page": 0,
  "results": [{
    "rank": 1,
    "doc_id": 0,
    "url": "https://example.com",
    "title": "Example Domain",
    "snippet": "Example Domain This domain is for use in...",
    "score": 0.1339
  }]
}

# What happened internally:
# 1. Query tokenized: ["example"]
# 2. Inverted index lookup: found doc_id=0 with freq=1
# 3. TF-IDF computed: score = 0.1339
# 4. Result formatted with title, snippet
# 5. Returned as JSON

# Step 4: Get suggestions
$ curl "http://localhost:8080/suggest?q=exa"
{"query": "exa", "suggestions": ["example", "examples"]}

# What happened internally:
# 1. Loaded all terms from inverted index
# 2. Filtered terms starting with "exa"
# 3. Returned top 5 matches
```

---

## File Structure and Data Flow

```
src/
├── crawler/
│   ├── url_frontier.py  ←───→ data/frontier.json (persists state)
│   ├── robot_parser.py  ←───→ fetches /robots.txt from web
│   ├── fetcher.py       ←───→ HTTP GET requests
│   ├── parser.py        ←───→ BeautifulSoup parsing
│   ├── deduplicator.py  ←───→ SHA-256 hashing
│   └── crawler.py       ←───→ orchestrates everything
│
├── indexer/
│   ├── tokenizer.py     ←───→ NLTK stopwords
│   ├── inverted_index.py ←→ data/inverted_index.json (persists)
│   ├── document_store.py ←→ data/documents.db (SQLite)
│   └── indexer.py       ←───→ coordinates indexing
│
├── searcher/
│   ├── query_processor.py
│   ├── retriever.py     ←───→ reads inverted_index
│   ├── searcher.py      ←───→ main search logic
│   └── autocomplete.py  ←───→ prefix matching
│
├── ranker/
│   ├── tfidf.py         ←───→ core ranking
│   ├── pagerank.py      ←───→ link analysis
│   ├── freshness.py     ←───→ time-based scoring
│   ├── ranker.py        ←───→ combines scores
│   └── formatter.py     ←───→ formats response
│
└── api/
    └── app.py           ←───→ Flask endpoints

data/
├── frontier.json        ←─── frontier state (JSON)
├── inverted_index.json  ←─── term → documents (JSON)
└── documents.db         ←─── SQLite database
```

---

## Summary

The system follows a clean pipeline architecture:
1. **Crawl** → Discover and fetch web pages
2. **Parse** → Extract structured data
3. **Index** → Build searchable data structures
4. **Search** → Process queries and return results
5. **Rank** → Sort by relevance and importance

Each component has a single responsibility, making the system modular and easy to understand.
