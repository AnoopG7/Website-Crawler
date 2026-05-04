# Web Search Engine - Implementation Plan

## Project Overview
Building a scalable web search engine with crawling, indexing, and ranking capabilities. The system should handle keyword searches with ranked results, respecting rate limits and duplicate detection.

---

## Phase 1: Project Setup & Core Infrastructure

### 1.1 Initialize Project Structure
```
web-search-engine/
├── src/
│   ├── crawler/
│   ├── indexer/
│   ├── searcher/
│   ├── ranker/
│   └── api/
├── data/
│   ├── urls_frontier.txt
│   ├── index/
│   └── documents/
├── config/
│   └── config.py
├── tests/
└── requirements.txt
```

### 1.2 Dependencies & Libraries
- **Web Scraping**: `requests`, `BeautifulSoup4`, `lxml`
- **Data Processing**: `collections`, `heapq`, `json`
- **Database**: SQLite (or MongoDB for scale)
- **Caching**: `functools.lru_cache` (or Redis for distributed)
- **Testing**: `pytest`, `unittest`
- **Utilities**: `logging`, `threading`, `queue`

### 1.3 Configuration Management
- Create `config.py` with:
  - Seed URLs
  - Rate limiting settings (requests per second)
  - Max pages to crawl
  - robots.txt compliance flags
  - Ranking weights (TF-IDF, PageRank, freshness)

### 1.4 Data Structures Setup
- Define data models:
  - `Document`: (doc_id, url, title, content, timestamp)
  - `IndexEntry`: (term, doc_id, frequency, positions)
  - `URLInfo`: (url, priority, status, last_crawled)

---

## Phase 2: Web Crawler Implementation

### 2.1 URL Frontier (Queue Management)
- **File**: `src/crawler/url_frontier.py`
- Implement priority queue (using `heapq`)
- Features:
  - Store URLs with priority (based on crawl frequency, domain importance)
  - Track visited URLs (set-based for O(1) lookup)
  - Persist frontier to disk (for fault tolerance)

### 2.2 Robot Parser & Rate Limiter
- **File**: `src/crawler/robot_parser.py`
- Parse `robots.txt` for each domain
- Implement rate limiting (time delay between requests to same domain)
- Track per-domain request history

### 2.3 Page Fetcher
- **File**: `src/crawler/fetcher.py`
- Fetch HTML content using `requests`
- Handle HTTP errors gracefully
- Timeout handling (30 seconds max)
- User-agent rotation
- Update last_crawled timestamp

### 2.4 Content Parser & Link Extractor
- **File**: `src/crawler/parser.py`
- Parse HTML using BeautifulSoup
- Extract:
  - Title
  - Main content (remove script, style, meta tags)
  - Outgoing links (href attributes)
  - Metadata (description, keywords if available)
- Normalize URLs (relative → absolute)
- Filter out non-HTTP(S) links

### 2.5 Duplicate Detection
- **File**: `src/crawler/deduplicator.py`
- Use URL-based hashing (MD5/SHA-256)
- Implement content-based deduplication:
  - Compute content hash to detect near-duplicates
  - Use set-based storage for quick lookups

### 2.6 Crawler Orchestrator
- **File**: `src/crawler/crawler.py`
- Main crawling loop:
  ```
  while frontier_not_empty():
    url = frontier.pop()
    if already_visited(url): continue
    html = fetcher.fetch(url)
    doc = parser.extract(html)
    save_document(doc)
    links = parser.extract_links(html)
    for link in links:
      if not deduplicator.is_duplicate(link):
        frontier.push(link, priority)
  ```
- Implement breadth-first search (BFS) strategy
- Optional: Multi-threaded crawling with thread pools

---

## Phase 3: Inverted Index & Indexing Engine

### 3.1 Tokenizer & Preprocessor
- **File**: `src/indexer/tokenizer.py`
- Tokenize text (split by spaces and punctuation)
- Lowercase conversion
- Remove stop words (the, a, is, etc.)
- Optional: Stemming (porter stemmer) or lemmatization

### 3.2 Inverted Index Builder
- **File**: `src/indexer/inverted_index.py`
- Data structure:
  ```python
  index = {
    "word": [
      {"doc_id": 1, "frequency": 3, "positions": [0, 45, 102]},
      {"doc_id": 5, "frequency": 1, "positions": [230]}
    ]
  }
  ```
- Features:
  - Term → List of (doc_id, frequency, term positions)
  - Support both in-memory and disk-based storage
  - Efficient serialization (JSON or pickle)

### 3.3 Document Storage
- **File**: `src/indexer/document_store.py`
- Store document metadata:
  - doc_id, url, title, content, word_count, timestamp
- Use SQLite for persistent storage
- Index doc_id for fast lookups

### 3.4 Indexing Pipeline
- **File**: `src/indexer/indexer.py`
- Main indexing process:
  1. Read documents from frontier/database
  2. Tokenize content
  3. Build inverted index entries
  4. Update/merge with existing index
  5. Persist to disk
- Support incremental indexing (update without full rebuild)

### 3.5 Index Persistence & Loading
- Save/load index from disk efficiently
- Implement caching for frequently accessed terms
- Support index versioning for incremental updates

---

## Phase 4: Query Processor & Search Logic

### 4.1 Query Tokenizer
- **File**: `src/searcher/query_processor.py`
- Parse user query
- Apply same preprocessing as indexing:
  - Tokenize
  - Lowercase
  - Remove stop words
- Support basic operators (optional):
  - Phrase search ("exact phrase")
  - Exclusion (-keyword)

### 4.2 Document Retriever
- **File**: `src/searcher/retriever.py`
- For each query term:
  1. Look up term in inverted index
  2. Collect matching documents
  3. Merge results (AND logic - docs matching all terms)
- Return candidate set of (doc_id, relevance_score)

### 4.3 Result Ranking & Sorting
- Rank retrieved documents using scoring function
- Return top-K results (default K=10)
- Support pagination (offset + limit)

### 4.4 Search Executor
- **File**: `src/searcher/searcher.py`
- Main search function:
  ```python
  def search(query, k=10, page=0):
    tokens = tokenizer.tokenize(query)
    candidate_docs = retriever.retrieve(tokens)
    ranked_results = ranker.rank(candidate_docs, tokens)
    return ranked_results[page*k : (page+1)*k]
  ```

---

## Phase 5: Ranking System Implementation

### 5.1 TF-IDF Scorer
- **File**: `src/ranker/tfidf.py`
- Calculate for each term in query:
  - TF (Term Frequency): frequency of term in document / total terms in document
  - IDF (Inverse Document Frequency): log(total_docs / docs_containing_term)
  - TF-IDF = TF × IDF
- Score per document: Sum of TF-IDF for all query terms

### 5.2 PageRank Calculator
- **File**: `src/ranker/pagerank.py`
- Simplified PageRank:
  ```
  PR(page) = (1-d)/N + d * Σ(PR(referrer_i) / outgoing_links_i)
  ```
  where d=0.85 (damping factor), N=total pages
- Use iterative computation (5-10 iterations for convergence)
- Store precomputed PageRank values

### 5.3 Freshness Scorer
- **File**: `src/ranker/freshness.py`
- Score based on days since last crawl:
  - Recent pages (< 7 days): score = 1.0
  - Old pages (> 30 days): score = 0.5
  - Linear interpolation between

### 5.4 Combined Ranking
- **File**: `src/ranker/ranker.py`
- Weighted combination:
  ```
  final_score = w1 * tfidf_score + w2 * pagerank_score + w3 * freshness_score
  ```
  - w1 = 0.5 (TF-IDF relevance)
  - w2 = 0.35 (PageRank importance)
  - w3 = 0.15 (Freshness)
- Normalize scores to [0, 1] range before combining

### 5.5 Result Formatting
- **File**: `src/ranker/formatter.py`
- For each result include:
  - Rank position
  - URL
  - Title
  - Snippet (first 150 chars of content)
  - Relevance score
  - Last crawled date

---

## Phase 6: API Layer & Integration

### 6.1 Search API
- **Endpoint**: `GET /search?q=keyword&page=0`
- Response:
  ```json
  {
    "query": "keyword",
    "total_results": 1543,
    "page": 0,
    "results": [
      {
        "rank": 1,
        "url": "https://example.com/page1",
        "title": "Example Page",
        "snippet": "This is a sample page...",
        "score": 0.95
      }
    ]
  }
  ```

### 6.2 Crawl Management API
- **Endpoint**: `POST /crawl`
- Input: Seed URLs
- Response: Crawl job ID, status

### 6.3 Index Status API
- **Endpoint**: `GET /status`
- Return:
  - Total documents indexed
  - Total unique terms
  - Last crawl time
  - Index size

### 6.4 Web Framework Setup
- Use Flask or FastAPI
- **File**: `src/api/app.py`
- Routes:
  - `/search` - Search functionality
  - `/crawl` - Trigger crawling
  - `/status` - System status
  - `/docs` - API documentation

### 6.5 Error Handling & Logging
- Implement comprehensive logging
- Handle edge cases:
  - Empty queries
  - No results found
  - Server errors
  - Timeout scenarios

---

## Phase 7: Testing & Optimization

### 7.1 Unit Tests
- **Directory**: `tests/`
- Test components:
  - Tokenizer edge cases
  - URL normalization
  - Inverted index operations
  - TF-IDF calculations
  - Deduplication logic

### 7.2 Integration Tests
- End-to-end search workflow
- Crawl → Index → Search pipeline
- API endpoint tests

### 7.3 Performance Testing
- Query latency measurement (target < 200ms)
- Index size and memory usage
- Crawling throughput

### 7.4 Optimization Opportunities
- **Caching**: LRU cache for popular searches
- **Index Sharding**: Partition index by first letter/hash
- **Multi-threading**: Parallel crawling (thread pool)
- **Lazy Loading**: Load index sections on demand
- **Compression**: Compress index for disk storage

### 7.5 Documentation
- Code documentation with docstrings
- README with setup instructions
- Architecture diagrams
- Example usage scripts

---

## Implementation Sequence (Recommended Order)

1. **Week 1**: Setup + Crawler (Phases 1-2)
   - Project structure and dependencies
   - URL frontier and basic fetcher
   - Parser and link extractor
   
2. **Week 2**: Indexing (Phase 3)
   - Tokenizer and preprocessing
   - Inverted index builder
   - Document storage

3. **Week 3**: Search & Ranking (Phases 4-5)
   - Query processor
   - Document retriever
   - TF-IDF and PageRank

4. **Week 4**: API & Polish (Phases 6-7)
   - REST API implementation
   - Testing and optimization
   - Documentation

---

## Key Metrics to Track

| Metric | Target | Measurement |
|--------|--------|-------------|
| Query Latency | < 200ms | Time from query submission to result return |
| Index Size | Reasonable | MB per crawled pages |
| Crawl Rate | > 100 pages/min | Pages crawled per minute |
| Precision | > 80% | Relevant results in top-10 |
| Index Freshness | Updated daily | Last crawl timestamp for pages |

---

## Scalability Extensions (Optional)

- **Distributed Crawling**: Multiple crawler workers
- **Index Sharding**: Partition by term hash
- **Caching Layer**: Redis for query results
- **Autocomplete**: Trie-based query suggestions
- **Analytics**: Click-through rate tracking
- **Search Refinement**: Faceted/filtered search

---

## Tech Stack Recommendation

- **Language**: Python 3.9+
- **Web Framework**: Flask or FastAPI
- **Database**: SQLite (single machine) or PostgreSQL (distributed)
- **Storage**: File system for index, JSON/pickle for serialization
- **Deployment**: Docker containers
- **Monitoring**: Python logging module

