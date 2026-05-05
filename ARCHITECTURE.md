# Web Search Engine - Architecture Overview

## System Design Document

This document explains the high-level architecture and component design of the Web Search Engine, following the requirements from `ps.txt`.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Client (Browser/API)                      │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ HTTP Requests
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API Layer (Flask)                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ /search  │  │ /crawl   │  │ /suggest │  │ /status │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
└───────┼───────────────┼─────────────┼─────────────┼────────────────┘
        │               │             │             │
        ▼               ▼             ▼             │
┌─────────────────────────────────────────────────────────────────────┐
│                     Core Components                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Searcher   │  │   Crawler    │  │      Ranker          │  │
│  │              │  │              │  │                      │  │
│  │ - Query Proc │  │ - URL       │  │ - TF-IDF (core)     │  │
│  │ - Retriever  │  │   Frontier  │  │ - PageRank (opt)    │  │
│  │ - Pagination │  │ - Fetcher   │  │ - Freshness (opt)   │  │
│  └──────┬───────┘  │ - Parser   │  │ - Combined Scoring  │  │
│         │           │ - Dedup     │  └──────────┬───────────┘  │
│         │           └──────┬───────┘             │              │
│         ▼                  ▼                     │              │
│  ┌──────────────┐  ┌──────────────┐           │              │
│  │   Indexer    │  │  RobotParser │           │              │
│  │              │  │              │           │              │
│  │ - Tokenizer  │  └──────────────┘           │              │
│  │ - Inv Index  │                             │              │
│  │ - Doc Store  │                             │              │
│  └──────┬───────┘                             │              │
└─────────┼──────────────────────────────────────┼──────────────┘
          │                                      │
          ▼                                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Storage Layer                               │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │ SQLite DB    │  │ Inverted     │  │ URL Frontier        │  │
│  │ (documents)  │  │ Index (JSON) │  │ State (JSON)        │  │
│  └──────────────┘  └──────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Complete System Design Diagram (Production-Ready Architecture)

This diagram shows the full production-ready architecture with all layers including API Gateway, Cache, Message Queue, Pub/Sub, and Workers.

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                           CLIENT LAYER                                        ║
║  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐              ║
║  │ Browser  │    │  Mobile  │    │   API    │    │  Admin   │              ║
║  │  Client  │    │  Client  │    │  Client  │    │ Dashboard│              ║
║  └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘              ║
╚═══════╪═══════════════╪═══════════════╪═══════════════╪═════════════════════╝
       │                │                │                │
       └────────────────┼────────────────┼────────────────┘
                        │                │
                        ▼                ▼
╔═══════════════════════════════════════════════════════════════════════════════╗
║                      API GATEWAY LAYER                                        ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │              Load Balancer (Nginx/HAProxy)                         │    ║
║  │  • SSL Termination  • Rate Limiting  • Health Checks              │    ║
║  └───────────────────────────────┬─────────────────────────────────────┘    ║
║                                  │                                          ║
║  ┌───────────────────────────────┴─────────────────────────────────────┐    ║
║  │              API Gateway (Flask/FastAPI)                            │    ║
║  │  • Auth (JWT/API Keys)  • Validation  • Versioning  • Logging      │    ║
║  └───────────────────────────────┬─────────────────────────────────────┘    ║
╚══════════════════════════════════╪═══════════════════════════════════════════╝
                                   │
                                   ▼
╔═══════════════════════════════════════════════════════════════════════════════╗
║                         CACHE LAYER (L1/L2)                                    ║
║  ┌──────────────────────┐        ┌──────────────────────┐                   ║
║  │   LRU Cache          │        │   Redis Cache        │                   ║
║  │   (In-Memory)        │        │   (Distributed)      │                   ║
║  │  • Search Results    │        │  • Sessions          │                   ║
║  │  • Autocomplete      │        │  • API Keys          │                   ║
║  │  • PageRank Scores   │        │  • Popular Queries   │                   ║
║  └──────────────────────┘        └──────────────────────┘                   ║
║              │                                           │                   ║
║              └───────────────┬───────────────────────────┘                   ║
║                              │  Cache Hit → Return Response                  ║
║                              ▼  Cache Miss                                  ║
╚══════════════════════════════╪═══════════════════════════════════════════════╝
                               │
                               ▼
╔═══════════════════════════════════════════════════════════════════════════════╗
║                       API ENDPOINTS LAYER                                      ║
║  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     ║
║  │ /search  │  │ /crawl   │  │ /suggest │  │ /status  │  │ /recrawl │     ║
║  │   GET    │  │   POST   │  │   GET    │  │   GET    │  │   POST   │     ║
║  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘     ║
║       │              │              │              │              │            ║
║       └──────────────┼──────────────┼──────────────┼──────────────┘            ║
║                      │              │              │                           ║
║                      ▼              ▼              ▼                           ║
║              ┌──────────────────────────────────────────┐                     ║
║              │       Query Processor (Searcher)         │                     ║
║              │  Tokenize → Retrieve → Rank → Results    │                     ║
║              └──────────────────────────────────────────┘                     ║
╚══════════════╪═══════════════════════════════════════════════════════════════╝
               │
               ▼
╔═══════════════════════════════════════════════════════════════════════════════╗
║                      MESSAGE QUEUE LAYER (Pub/Sub)                            ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │              Task Queue (RabbitMQ/Kafka)                            │    ║
║  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │    ║
║  │  │ crawl_tasks  │  │ recrawl_tasks│  │ index_tasks  │           │    ║
║  │  └──────────────┘  └──────────────┘  └──────────────┘           │    ║
║  └───────────────────────────────┬─────────────────────────────────────┘    ║
║                                  │                                          ║
║              ┌───────────────────┴───────────────────┐                      ║
║              │                                       │                      ║
║              ▼                                       ▼                      ║
║  ┌──────────────────────┐              ┌──────────────────────┐           ║
║  │     Publisher        │              │    Subscribers       │           ║
║  │  (API/Admin Endpoints)              │   (Worker Pool)      │           ║
║  └──────────────────────┘              └──────────────────────┘           ║
╚════════════════════════╪═══════════════════════════════════════════════════╝
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
╔════════╪═════════════╪═════════════╪══════════════════════════════════════╗
║                    CRAWLER WORKERS LAYER                                    ║
║        ▼                          ▼                          ▼              ║
║  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐               ║
║  │ Worker 1 │  │ Worker 2 │  │ Worker 3 │  │ Worker N │               ║
║  │          │  │          │  │          │  │          │               ║
║  │ • Fetch  │  │ • Fetch  │  │ • Fetch  │  │ • Fetch  │               ║
║  │ • Parse  │  │ • Parse  │  │ • Parse  │  │ • Parse  │               ║
║  │ • Extract│  │ • Extract│  │ • Extract│  │ • Extract│               ║
║  │ • Links  │  │ • Links  │  │ • Links  │  │ • Links  │               ║
║  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘               ║
║       │              │              │              │                      ║
╚═══════╪══════════════╪══════════════╪══════════════╪═════════════════════╝
        │              │              │              │
        └──────────────┼──────────────┼──────────────┘
                       │              │
                       ▼              ▼
╔═════════════════╪══════════════╪════════════════════════════════════════╗
║                INDEXER WORKERS LAYER                                      ║
║        ▼                          ▼                          ▼              ║
║  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐               ║
║  │ Indexer 1│  │ Indexer 2│  │ Indexer 3│  │ Indexer N│               ║
║  │          │  │          │  │          │  │          │               ║
║  │ • Token  │  │ • Token  │  │ • Token  │  │ • Token  │               ║
║  │ • Build  │  │ • Build  │  │ • Build  │  │ • Build  │               ║
║  │ • InvIdx │  │ • InvIdx │  │ • InvIdx │  │ • InvIdx │               ║
║  │ • Update │  │ • Update │  │ • Update │  │ • Update │               ║
║  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘               ║
║       │              │              │              │                      ║
╚═══════╪══════════════╪══════════════╪══════════════╪═════════════════════╝
        │              │              │              │
        └──────────────┼──────────────┼──────────────┘
                       │              │
                       ▼              ▼
╔═══════════════════════════════════════════════════════════════════════════════╗
║                          STORAGE LAYER                                        ║
║  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────┐   ║
║  │   Inverted Index     │  │   Document Store     │  │  URL Frontier    │   ║
║  │   (Sharded/JSON)     │  │   (SQLite/Sharded)   │  │  (Priority Q)    │  ║
║  │  • Term → Docs       │  │  • doc_id, url       │  │  • Pending URLs  │  ║
║  │  • Positions         │  │  • title, content    │  │  • Visited Set   │  ║
║  │  • Frequencies       │  │  • metadata          │  │  • Rate Limits   │  ║
║  └──────────────────────┘  └──────────────────────┘  └──────────────────┘  ║
║                                                                               ║
║  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────┐  ║
║  │   Link Graph         │  │   Object Storage     │  │  Raw HTML Store  │  ║
║  │   (PageRank)         │  │   (S3/MinIO)         │  │  (S3/MinIO)      │  ║
║  │  • PageRank Scores   │  │  • Images            │  │  • HTML Files    │  ║
║  │  • Link Structure    │  │  • Assets            │  │  • Snapshots     │  ║
║  └──────────────────────┘  └──────────────────────┘  └──────────────────┘  ║
╚═══════════════════════════════════════════════════════════════════════════════╝

```

### Layer Legend
| Symbol | Meaning |
|--------|---------|
| `╔═╗║╚╝` | Major system boundary |
| `┌─┐│└┘` | Component box |
| `▶` / `▼` | Data flow direction |
| `→` | Immediate response |
| `┼` | Connection point |

---

## Component Breakdown

### 1. API Layer (`src/api/`)

**Purpose**: Exposes RESTful endpoints for client interactions.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/search` | GET | Accept search queries, return ranked results |
| `/crawl` | POST | Trigger crawling with seed URLs |
| `/suggest` | GET | Provide autocomplete suggestions |
| `/status` | GET | Return system statistics |
| `/recrawl` | POST | Re-crawl stale content |

**Key Files**:
- `app.py`: Flask application with route definitions

**Design Decisions**:
- Uses Flask for lightweight REST API
- Implements LRU caching for popular queries (`functools.lru_cache`)
- Test client used for internal testing

---

### 2. Crawler (`src/crawler/`)

**Purpose**: Discover and fetch web pages across the internet.

#### URL Frontier (`url_frontier.py`)
- **Data Structure**: Priority queue using `heapq`
- **Persistence**: Saves state to `data/frontier.json`
- **Features**:
  - Track visited URLs (prevent re-crawling)
  - Per-domain rate limiting
  - Priority-based URL scheduling

#### Robot Parser (`robot_parser.py`)
- **Purpose**: Respect `robots.txt` files
- **Features**:
  - Parse robots.txt for each domain
  - Check if URL is allowed
  - Extract crawl delay preferences
  - Cache parsed robots.txt (1 hour TTL)

#### Page Fetcher (`fetcher.py`)
- **Purpose**: Fetch HTML content from URLs
- **Features**:
  - HTTP GET with custom headers
  - User-agent rotation
  - Retry logic (3 attempts with exponential backoff)
  - Timeout handling (30 seconds)

#### Content Parser (`parser.py`)
- **Purpose**: Extract structured data from HTML
- **Uses**: BeautifulSoup4 with lxml parser
- **Extracts**:
  - Title
  - Main text content (removes scripts, styles)
  - Outgoing links (normalized to absolute URLs)
  - Metadata (description, keywords)

#### Deduper (`deduplicator.py`)
- **Purpose**: Prevent duplicate crawling/indexing
- **Methods**:
  - URL-based hashing (SHA-256)
  - Content-based hashing (SHA-256)

#### Crawler Orchestrator (`crawler.py`)
- **Algorithm**: Breadth-First Search (BFS)
- **Flow**:
  1. Pop URL from frontier
  2. Check robots.txt compliance
  3. Respect rate limits
  4. Fetch page
  5. Parse content and extract links
  6. Add new links to frontier
  7. Mark URL as visited

---

### 3. Indexer (`src/indexer/`)

**Purpose**: Parse and store searchable representations of web pages.

#### Tokenizer (`tokenizer.py`)
- **Function**: Convert text to searchable tokens
- **Steps**:
  1. Lowercase conversion
  2. Split by word boundaries
  3. Remove stop words (using NLTK)
  4. Optional: Porter Stemming

#### Inverted Index (`inverted_index.py`)
- **Data Structure**:
```python
{
  "term": [
    {"doc_id": 1, "frequency": 3, "positions": [0, 45, 102]},
    {"doc_id": 5, "frequency": 1, "positions": [230]}
  ]
}
```
- **Purpose**: Enable O(1) lookup of documents containing a term
- **Persistence**: JSON file at `data/inverted_index.json`

#### Document Store (`document_store.py`)
- **Database**: SQLite
- **Schema**:
```sql
CREATE TABLE documents (
    doc_id INTEGER PRIMARY KEY,
    url TEXT UNIQUE,
    title TEXT,
    content TEXT,
    word_count INTEGER,
    last_crawled REAL,
    links TEXT  -- JSON array of URLs
)
```
- **Purpose**: Persistent storage of document metadata

#### Indexer Pipeline (`indexer.py`)
- **Purpose**: Coordinate indexing of crawled documents
- **Features**:
  - Batch indexing
  - Incremental indexing for updates

---

### 4. Searcher (`src/searcher/`)

**Purpose**: Process user queries and return relevant results.

#### Query Processor (`query_processor.py`)
- **Function**: Tokenize and preprocess user queries
- **Same pipeline as indexing**: lowercase, stopword removal, optional stemming

#### Retriever (`retriever.py`)
- **Function**: Fetch candidate documents for query terms
- **Logic**:
  1. Tokenize query
  2. Look up each term in inverted index
  3. Merge results (AND logic - documents matching all terms)
  4. Return candidate set with term frequencies

#### Searcher (`searcher.py`)
- **Function**: Orchestrate search pipeline
- **Features**:
  - Call query processor
  - Call retriever
  - Call ranker
  - Apply pagination
  - Return formatted results

#### Autocomplete (`autocomplete.py`)
- **Function**: Provide real-time query suggestions
- **Method**: Prefix matching against indexed terms
- **Features**:
  - Case-insensitive prefix matching
  - Limited to top 5 suggestions

---

### 5. Ranker (`src/ranker/`)

**Purpose**: Rank pages using relevance, popularity, and signals.

#### TF-IDF Scorer (`tfidf.py`) - **Core Ranking**
- **TF (Term Frequency)**: `frequency in doc / total terms in doc`
- **IDF (Inverse Document Frequency)**: `log((total_docs + 1) / (docs_with_term + 1)) + 1`
- **TF-IDF**: `TF × IDF`
- **Final Score**: Sum of TF-IDF for all query terms

#### PageRank Scorer (`pagerank.py`) - **Optional**
- **Algorithm**: Simplified PageRank with iterative computation
- **Formula**: `PR(page) = (1-d)/N + d × Σ(PR(referrer) / outgoing_links)`
- **Parameters**:
  - Damping factor (d): 0.85
  - Iterations: 10
- **Link Graph**: Built from crawled documents' outgoing links

#### Freshness Scorer (`freshness.py`) - **Optional**
- **Purpose**: Boost recently crawled pages
- **Scoring**:
  - < 7 days: score = 1.0
  - > 30 days: score = 0.5
  - Linear interpolation between

#### Combined Ranker (`ranker.py`)
- **Formula**:
```
final_score = w1 × tfidf_score + w2 × pagerank_score + w3 × freshness_score
```
- **Default Weights**:
  - w1 (TF-IDF): 0.5
  - w2 (PageRank): 0.35
  - w3 (Freshness): 0.15

#### Result Formatter (`formatter.py`)
- **Purpose**: Format search results for API response
- **Includes**: rank, URL, title, snippet, score, last crawled date

---

## Data Flow

### Crawling Flow
```
Seed URLs → URL Frontier → Robot Parser → Page Fetcher → Content Parser
                                                        ↓
                                              Extract Links → Back to Frontier
                                              Extract Content → Document Store
                                              Extract Terms → Inverted Index
```

### Search Flow
```
User Query → Query Processor → Tokenizer
                                  ↓
                            Inverted Index Lookup
                                  ↓
                            Retrieve Documents
                                  ↓
                            Ranker (TF-IDF + PageRank + Freshness)
                                  ↓
                            Sort by Score → Pagination → API Response
```

---

## Non-Functional Requirements Implementation

### Low Latency (< 200ms)
- **Inverted Index**: O(1) term lookup
- **LRU Cache**: Caches popular query results
- **Measured Latency**: ~0.5ms for cached searches

### Scalability
- **Current Scope**: Handles thousands of pages efficiently with O(1) index lookups

### Fault Tolerance
- **Frontier Persistence**: URL frontier state saved to disk
- **SQLite**: ACID-compliant document storage
- **Resume Capability**: Crawler can resume after crash

### Freshness
- **Incremental Crawling**: `/recrawl` endpoint
- **Stale Content Detection**: Pages older than 7 days
- **Re-indexing**: Update index with fresh content

---

## Technology Choices

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Language | Python 3.10+ | Rich ecosystem, easy prototyping |
| Web Framework | Flask | Lightweight, simple REST API |
| HTML Parsing | BeautifulSoup4 + lxml | Fast, flexible parsing |
| HTTP Requests | requests | Simple, widely-used |
| Database | SQLite | Zero-config, file-based, reliable |
| Text Processing | NLTK | Stop words, stemming support |
| Caching | functools.lru_cache | Built-in, no extra dependencies |
