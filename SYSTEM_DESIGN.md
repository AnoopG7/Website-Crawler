# System Design Document - Web Search Engine

## Problem Statement
Design and build a scalable web search engine that can crawl web pages, index content, and return ranked search results for user queries. The system should efficiently handle large-scale data, continuously update indexes, and rank results based on relevance and importance.

---

## Requirements Analysis

### Functional Requirements
| ID | Requirement | Implementation |
|----|-------------|----------------|
| FR1 | Crawl web pages from seed URLs | `src/crawler/crawler.py` - BFS crawler |
| FR2 | Extract content and metadata | `src/crawler/parser.py` - BeautifulSoup extraction |
| FR3 | Store indexed data for fast lookup | `InvertedIndex` + SQLite document store |
| FR4 | Search using keywords | `src/searcher/searcher.py` - query processing |
| FR5 | Rank results by relevance | `src/ranker/ranker.py` - TF-IDF + signals |
| FR6 | Handle duplicate content | `src/crawler/deduplicator.py` - SHA-256 hashing |
| FR7 | Support pagination | `searcher.search(page, page_size)` |

### Non-Functional Requirements
| ID | Requirement | Target | Implementation |
|----|-------------|--------|----------------|
| NFR1 | Low Latency | < 200ms | Inverted index O(1) lookup + LRU cache |
| NFR2 | Scalability | Billions of pages | Index sharding ready, distributed crawling (future) |
| NFR3 | Freshness | Regular updates | Incremental re-crawling `/recrawl` |
| NFR4 | Availability | Search always works | Persistent storage, fault tolerance |
| NFR5 | Fault Tolerance | Handle failures | Frontier persistence, SQLite ACID |
| NFR6 | Consistency | Eventual OK | Async crawling, eventual index consistency |

---

## Architecture Decisions

### 1. Why Inverted Index?
**Decision**: Use inverted index (term → documents) for search.

**Alternatives Considered**:
- Forward index (document → terms): Slow for keyword search
- No index: O(n) scan of all documents

**Rationale**:
- Enables O(1) lookup for query terms
- Standard approach used by Google, Bing
- Easy to update incrementally

**Trade-off**: Index takes storage space, but search speed is critical.

### 2. Why TF-IDF for Ranking?
**Decision**: Use TF-IDF as core ranking algorithm.

**Formula**:
```
TF = term frequency in document / total terms in document
IDF = log((total_docs + 1) / (docs_with_term + 1)) + 1
TF-IDF = TF × IDF
```

**Alternatives Considered**:
- BM25: More accurate but complex
- Pure term frequency: Ignores term rarity
- Vector space model: Overkill for student project

**Rationale**:
- Simple to implement
- Meets student-level expectation in `ps.txt`
- Effective for basic relevance

**Trade-off**: Less accurate than ML-based ranking, but sufficient for scope.

### 3. Why SQLite for Document Storage?
**Decision**: Use SQLite for storing document metadata.

**Alternatives Considered**:
- JSON files: No querying, corruption risk
- PostgreSQL: Overkill for single-machine deployment
- MongoDB: Requires separate server

**Rationale**:
- Zero-configuration, file-based
- ACID compliance for data integrity
- Fast lookups with indexed `doc_id`
- Meets "Distributed File System + DB" from HLD (simplified)

**Trade-off**: Not distributed, but can migrate to PostgreSQL later.

### 4. Why BFS for Crawling?
**Decision**: Use Breadth-First Search for web crawling.

**Alternatives Considered**:
- DFS: Might get stuck in deep link chains
- Priority-based: Needs complex priority calculation

**Rationale**:
- Explores broadly starting from seed URLs
- Prevents deep crawling of single domain
- Simple to implement with queue

**Trade-off**: Doesn't prioritize "important" pages, but can be extended.

### 5. Why robots.txt Compliance?
**Decision**: Respect `robots.txt` by default.

**Rationale**:
- Ethical crawling practice
- Avoids IP bans
- Required by `ps.txt` specification

**Trade-off**: May miss some pages, but crawl rate is not the priority.

---

## Component Interactions

### Sequence Diagram: Crawl Flow
```
User/APIO ──> Crawler: start_crawl(seed_urls)
Crawler ──> URLFrontier: add_url(url)
Crawler ──> URLFrontier: get_next_url()
Crawler ──> RobotParser: can_fetch(url)?
RobotParser ──> robots.txt: GET /robots.txt
RobotParser ──> Crawler: allowed (true/false)
Crawler ──> PageFetcher: fetch(url)
PageFetcher ──> Web: GET url
Web ──> PageFetcher: HTML content
Crawler ──> ContentParser: parse(html, url)
ContentParser ──> Crawler: parsed data + links
Crawler ──> Deduper: is_duplicate(url/content)?
Crawler ──> DocumentStore: add_document(doc)
Crawler ──> InvertedIndex: add_document(doc_id, tokens)
Crawler ──> URLFrontier: add_url(link) for each link
Crawler ──> URLFrontier: mark_visited(url)
```

### Sequence Diagram: Search Flow
```
User ──> API: GET /search?q=example
API ──> Searcher: search(query, page)
Searcher ──> QueryProcessor: process(query)
QueryProcessor ──> Searcher: tokens
Searcher ──> Retriever: retrieve(tokens)
Retriever ──> InvertedIndex: get_documents(term)
InvertedIndex ──> Retriever: entries [doc_id, freq]
Retriever ──> Searcher: candidates {doc_id: score}
Searcher ──> Ranker: rank(candidates, tokens)
Ranker ──> TFIDF: score(doc_id, tokens)
Ranker ──> PageRank: get_score(doc_id)
Ranker ──> Freshness: score(doc_id)
Ranker ──> Searcher: ranked [(doc_id, score)]
Searcher ──> ResultFormatter: format(doc_id, score)
ResultFormatter ──> Searcher: formatted result
Searcher ──> API: {query, total_results, results}
API ──> User: JSON response
```

---

## Data Models

### Document
```python
{
    "doc_id": int,          # Unique identifier
    "url": str,             # Original URL
    "title": str,           # Page title
    "content": str,         # Extracted text
    "word_count": int,      # Number of words
    "last_crawled": float,  # Unix timestamp
    "links": List[str]      # Outgoing URLs
}
```

### Inverted Index Entry
```python
{
    "term": [
        {
            "doc_id": int,
            "frequency": int,
            "positions": List[int]
        }
    ]
}
```

### URL Frontier Entry
```python
{
    "frontier": [(priority, counter, url), ...],
    "visited": [url1, url2, ...],
    "url_status": {url: "pending"|"crawled"|"failed"},
    "domain_last_access": {domain: timestamp},
    "counter": int
}
```

---

## Scalability Considerations

### Current Limitations
1. **Single-threaded crawling**: Can only fetch one page at a time
2. **In-memory index**: Inverted index loaded entirely in memory
3. **File-based persistence**: JSON serialization is slow for large indexes

### Scaling Strategies (Future Work)

#### 1. Distributed Crawling
```
                    ┌──────────────┐
                    │  Master Node │
                    │ (URL Frontier)│
                    └───────┬──────┘
                  /─────┴─────\  
         ┌─────────┐  ┌─────────┐  ┌─────────┐
         │ Worker 1 │  │ Worker 2 │  │ Worker 3 │
         └─────────┘  └─────────┘  └─────────┘
```

#### 2. Index Sharding
```
Shard 1: terms A-C → Server 1
Shard 2: terms D-F → Server 2
...
Shard N: terms X-Z → Server N
```

#### 3. Caching Layer
```
Query → LRU Cache → (hit) → Return
                  → (miss) → Index Lookup → Ranker → Cache → Return
```

---

## Trade-offs Summary

| Decision | Pros | Cons | Chosen For |
|----------|------|------|------------|
| Inverted Index | Fast lookup, standard | Storage overhead | Search speed |
| TF-IDF | Simple, effective | Not personalized | Student requirement |
| SQLite | Zero-config, ACID | Not distributed | Simplicity |
| BFS Crawling | Broad coverage | No priority | Simple implementation |
| robots.txt | Ethical, safe | Fewer pages | Best practice |

---

## Metrics and Monitoring

### Key Metrics to Track
| Metric | Target | Current Status |
|--------|--------|----------------|
| Query Latency | < 200ms | ~0.5ms (cached) |
| Index Size | Reasonable | ~MBs per 1000 pages |
| Crawl Rate | > 100 pages/min | ~30 pages/min (with rate limits) |
| Precision@10 | > 80% | Not measured yet |
| Index Freshness | Daily updates | Via `/recrawl` endpoint |

---

## Conclusion

The system successfully implements all core requirements from `ps.txt`:
- ✅ Web crawling with BFS, robots.txt compliance, deduplication
- ✅ Inverted index for fast keyword lookup
- ✅ TF-IDF based ranking with optional PageRank and freshness
- ✅ REST API with search, crawl, and autocomplete endpoints
- ✅ Pagination support
- ✅ Fault tolerance via persistent storage
- ✅ Performance meeting latency requirements

The design is intentionally kept simple for student-level implementation while leaving room for scalability extensions.
