# 🔍 Web Search Engine - Comprehensive Code Review & Feedback

**Date**: May 5, 2026  
**Project**: Web Search Engine (System Design Mini Project)  
**Status**: Solid foundation with critical bugs to fix

---

## **CRITICAL ISSUES** ⛔

### 1. **LRU Cache Function Will CRASH** (app.py, line 16)
```python
@lru_cache(maxsize=100)
def cached_search(query: str, page: int):
    return searcher.search(query, page=page)  # Returns dict
```

**Problem**: `lru_cache` requires the function to return a hashable type. Dict is not hashable, so this crashes on first non-identical query or after modifications.

**Impact**: Every second search request likely fails.

**Root Cause**: Decorator expects immutable return types (int, str, tuple), not dict.

---

### 2. **Missing Import in robot_parser.py** (Line 21)
```python
def _get_parser(self, domain: str, url: str) -> Optional[RobotFileParser]:
```

**Problem**: Uses `Optional` type hint but doesn't import from `typing`.

**Impact**: Runtime NameError if type checking is enabled or in strict environments.

---

### 3. **Retriever Uses OR Logic Instead of AND** (retriever.py, lines 9-18)
```python
def retrieve(self, query_tokens: list) -> dict:
    candidate_docs = {}
    for token in query_tokens:
        entries = self.index.get_documents(token)
        for entry in entries:
            doc_id = entry["doc_id"]
            if doc_id not in candidate_docs:
                candidate_docs[doc_id] = {"score": 0, "freq_sum": 0}
            candidate_docs[doc_id]["freq_sum"] += entry["frequency"]  # ← Union (OR)
    return candidate_docs
```

**Problem**: This returns ALL documents containing ANY query term (union). For query "python programming", it returns docs with "python" OR "programming", not both.

**Expected**: Documents containing ALL query terms (intersection).

**Impact**: Poor search quality—irrelevant results returned.

**Example**:
```
Query: "python programming"
Returns:
  ✗ Doc 1: "I love python snakes" (has python, but no programming)
  ✓ Doc 2: "python and programming" (has both)
  ✗ Doc 3: "Learn programming online" (has programming, but no python)
```

**Why It's Critical**: This violates the fundamental definition of search. User expects AND logic.

---

## **HIGH-SEVERITY ISSUES** 🔴

### 4. **POST /crawl Endpoint Missing Input Validation** (app.py, line 36)
```python
@app.route("/crawl", methods=["POST"])
def crawl():
    urls = request.json.get("urls", []) if request.is_json else []  # Empty list silently accepted
    crawler = Crawler()
    docs = crawler.start_crawl(urls if urls else None)  # Crawls seed_urls if empty
```

**Problems**:
- No error if `urls` array is empty
- Creates brand new Crawler (loses state/progress)
- Silent fallback to seed_urls is confusing
- No error handling for network failures
- Synchronous long-running operation blocks entire API

**Expected behavior**: Return 400 Bad Request if urls empty.

**Impact**: Users get confused responses; API becomes unresponsive during crawls.

---

### 5. **InvertedIndex Overwrite on Same doc_id** (inverted_index.py, line 16)
```python
def add_document(self, doc_id: int, tokens: list) -> None:
    # ...
    for term, freq in term_freq.items():
        if term not in self.index:
            self.index[term] = []
        self.index[term].append({  # ← Appends even if doc_id already exists
            "doc_id": doc_id,
            "frequency": freq,
            "positions": term_positions[term]
        })
```

**Problem**: If same doc_id indexed twice, it creates duplicate entries in the inverted index.

**Impact**: Scoring gets corrupted (same doc counted multiple times).

**Example**:
```
Index for "python": 
  [{"doc_id": 1, "freq": 5}, {"doc_id": 1, "freq": 3}]  ← Duplicate!
```

**Result**: TF-IDF scores wrong for that doc.

---

### 6. **Ranker Computes PageRank at Init** (ranker.py, line 11)
```python
class Ranker:
    def __init__(self):
        # ...
        self.pagerank.compute()  # Called every time Ranker() is created!
```

**Problems**:
- PageRank computed on every API request (expensive: O(n² × iterations))
- With 10k documents and 10 iterations = 1M+ comparisons per search
- Should only compute after new crawl, not before every search

**Impact**: API slows to a crawl. /search takes seconds instead of <200ms.

**Fix Strategy**: Compute once after crawl completes, cache in file.

---

### 7. **URLFrontier State Loading Has Bug** (url_frontier.py, line 72)
```python
def _load(self) -> None:
    try:
        with open(self.persist_path, "r") as f:
            state = json.load(f)
        # Convert lists back to tuples for proper heapq comparison
        self.frontier = [tuple(item) for item in state.get("frontier", [])]
```

**Problem**: Tuples with list indices aren't properly converted. After reload, heap structure may be invalid.

**Impact**: Crawl priorities broken after restart. URLs processed in wrong order.

**Heap Requirements**: Elements must be comparable. Tuples of (priority: int, counter: int, url: str) work fine, but need proper reconstruction.

---

## **MEDIUM-SEVERITY ISSUES** 🟠

### 8. **Deduplicator Doesn't Persist** (deduplicator.py)
```python
class Deduper:
    def __init__(self):
        self.url_hashes: Set[str] = set()  # ← Lost on restart!
        self.content_hashes: Set[str] = set()
```

**Problem**: In-memory only. On crawler restart, same URLs crawled again.

**Impact**: Duplicate pages indexed multiple times → inflated index, wasted storage.

**Example**:
```
Crawl 1: 1000 pages, index has 1000 docs
Restart crawler
Crawl 2: Crawls same 1000 pages again, index now has 2000 docs (duplicates!)
```

---

### 9. **Document Store ADD_DOCUMENT Silent Failure** (document_store.py, line 44)
```python
try:
    cursor.execute("INSERT OR REPLACE INTO documents...")
    conn.commit()
except sqlite3.IntegrityError:
    pass  # ← Silent failure! No logging
finally:
    conn.close()
```

**Problem**: Silently ignores errors. If database corrupted or out of space, you won't know.

**Impact**: Data loss without any warning. Breaks debugging.

**Better approach**: Log errors, return success/failure status.

---

### 10. **Autocomplete Performance Issue** (autocomplete.py, line 11)
```python
def suggest(self, prefix: str, limit: int = 5) -> list:
    prefix = prefix.lower()
    terms = self._get_terms()  # Loads ALL terms
    suggestions = []
    for term in terms:  # ← Linear scan O(n)
        if term.startswith(prefix):
```

**Problem**: Linear scan over all terms. With 100k terms, each suggest() is slow.

**Complexity**: O(n) per suggestion, should be O(prefix_length).

**Expected**: Use Trie data structure for fast prefix matching.

**Current Performance**: 100k terms = 100k comparisons per keystroke (network latency hides this but still bad).

---

## **LOGIC & DESIGN ISSUES** 🟡

### 11. **API Response Format Inconsistent** (app.py, line 27)
```python
result = cached_search(query, page)
for i, res in enumerate(result["results"], 1):
    res["rank"] = i  # ← Modifying cached result!
```

**Problem**: Modifying the cached dict in-place. Second identical request gets modified ranks.

**Example**:
```
Request 1: /search?q=python&page=0
  Returns: rank=[1,2,3]
  Cache stores this
  Modifies in-place: res["rank"] = 1,2,3

Request 2: /search?q=python&page=0
  Gets cached version (already modified)
  Modifies again: res["rank"] = 1,2,3 (but dict already has rank field)
  Messes up response
```

---

### 12. **DocumentStore get_all_documents() Inefficient**
```python
def get_all_documents(self) -> list:
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents")  # ← Fetches ALL rows
    rows = cursor.fetchall()
```

**Problem**: Loads entire database into memory. With 1M documents, crashes.

**Impact**: PageRank and freshness scoring fail with large datasets.

**Expected**: Add limit/offset for pagination or streaming.

---

### 13. **PageRank Computes Expensive Loop Every Request**
```python
def compute(self) -> None:
    docs = self.store.get_all_documents()  # ← Fetches ALL docs from DB
    N = len(docs)
    # ... O(n² × iterations) computation
```

**Scenario**: With 10k docs, 10 iterations = 1M+ loop iterations. Every search request triggers this.

**Result**: Search latency: 5-10 seconds (violates <200ms requirement).

---

### 14. **IncrementalCrawler Re-Adds URLs Incorrectly** (incremental.py, line 24)
```python
crawler = Crawler()
# Override frontier with stale URLs
for url in stale_urls:
    crawler.frontier.add_url(url, priority=0)
new_docs = crawler.start_crawl(stale_urls)  # ← Passes stale_urls but frontier already has them
```

**Problem**: Logic confusing. Adds URLs to frontier, then passes same URLs as parameter. What's the actual flow?

**Expected**: Either pass to frontier OR as parameter, not both.

---

## **MISSING FEATURES / INCOMPLETE** 📋

### 15. **No Request Validation**
- `/search?q=<blank>` accepted (fixed in app.py but not in searcher)
- No max query length
- No sanitization against SQL injection (uses parameterized queries ✓ but good to verify all)

### 16. **Error Handling Missing**
- No try-catch in searcher.search()
- No error response for malformed JSON in POST /crawl
- No timeout handling for long crawls

### 17. **No Logging for Debugging**
- Silent failures throughout
- Errors not reported to admin
- No performance metrics
- Crawler logs exist (good!) but API doesn't

### 18. **Asyncio Not Used**
- POST /crawl blocks entire API during crawl
- Should use threading or async queue
- Flask can handle in background with Celery or threading

---

## **TEST COVERAGE ASSESSMENT** 📊

### Tests That Exist ✅
- Tokenizer (edge cases covered)
- Inverted Index (basic operations)
- URL Frontier (persistence)
- TF-IDF (scoring)
- Performance (latency, size checks)

### Critical Tests Missing ❌
- Retriever AND logic (the OR bug would be caught here)
- Ranker weighted score calculation
- Robot parser functionality
- API error responses
- Deduplicator persistence
- Incremental crawler
- Duplicate index entry handling
- Cache consistency

---

## **WHAT'S WORKING WELL** ✅

1. **Clean modular architecture** - Good separation of concerns (crawler, indexer, searcher, ranker)
2. **Proper config management** - Centralized dataclass config, easy to adjust
3. **Database schema** - Well-designed SQLite schema with proper migrations
4. **Crawler robustness** - Good robots.txt compliance, rate limiting per domain
5. **Multi-factor ranking** - TF-IDF + PageRank + Freshness signals combined
6. **Test infrastructure** - pytest setup with test files in place
7. **Comprehensive README** - Good documentation with quick start
8. **Parser quality** - Proper HTML cleaning, link normalization
9. **Git initialization** - Version control ready
10. **Validation script** - Good for verifying PS requirements

---

## **PRIORITY FIX LIST** (1-10)

| Priority | Issue | Complexity | Impact | File |
|----------|-------|-----------|--------|------|
| **P0** | Fix LRU cache (crashes on dict) | Low | Blocks API | app.py:16 |
| **P0** | Fix retriever AND logic | Medium | Wrong results | retriever.py:9 |
| **P1** | Add Optional import | Low | Type error | robot_parser.py:1 |
| **P1** | Fix duplicate index entries | Medium | Corrupt scores | inverted_index.py:16 |
| **P1** | Cache PageRank (not per-request) | High | API slow | ranker.py:11 |
| **P2** | Add input validation to POST /crawl | Low | Security | app.py:36 |
| **P2** | Persist deduplicator | Medium | Duplicate pages | deduplicator.py:1 |
| **P2** | Make /crawl async | High | Non-blocking | app.py:36 |
| **P3** | Add error logging | Low | Debugging | document_store.py:44 |
| **P3** | Optimize autocomplete (use Trie) | Medium | Latency | autocomplete.py:11 |

---

## **RECOMMENDED FIX SEQUENCE**

### Phase 1: Critical Fixes (1-2 hours)
1. Fix LRU cache in app.py
2. Fix retriever AND logic in retriever.py
3. Add Optional import in robot_parser.py

### Phase 2: High-Impact Fixes (2-3 hours)
4. Cache PageRank after compute, don't recompute on every request
5. Fix duplicate index entries in inverted_index.py
6. Add input validation to POST /crawl

### Phase 3: Quality Improvements (1-2 hours)
7. Persist deduplicator state to JSON
8. Add error logging throughout
9. Make /crawl endpoint async with threading

### Phase 4: Optimization (1 hour)
10. Optimize autocomplete with Trie or binary search

---

## **ARCHITECTURE STRENGTHS**

✅ **Modular Design**: Each component (crawler, indexer, searcher, ranker) is independent and testable.

✅ **Data Persistence**: Proper use of SQLite for documents and JSON for index.

✅ **Configuration**: Centralized config with dataclasses makes it easy to tune.

✅ **API Design**: REST endpoints follow conventions (GET for retrieval, POST for mutations).

✅ **Multi-factor Ranking**: Combines TF-IDF (relevance), PageRank (importance), Freshness (recency).

---

## **SCALABILITY CONSIDERATIONS**

Currently works for: ~10k-100k documents

**Bottlenecks**:
1. PageRank O(n²) computation → sharded computation needed
2. Full index load → implement lazy loading/sharding by term
3. SQLite single file → distribute documents across nodes
4. Synchronous crawl → thread pool or distributed crawlers

---

## **NEXT STEPS AFTER FIXES**

1. ✅ Fix all P0 and P1 issues
2. ✅ Run full test suite to verify
3. ✅ Performance test: measure search latency (<200ms requirement)
4. ✅ Crawl larger dataset (1000+ pages) to validate
5. ✅ Document fixes in code comments
6. ✅ Consider adding distributed components (optional/advanced)

---

## **FINAL ASSESSMENT**

| Metric | Score | Notes |
|--------|-------|-------|
| Architecture | 9/10 | Clean, modular, well-organized |
| Implementation | 6/10 | Good basics, but critical bugs prevent it from working |
| Testing | 7/10 | Tests exist but miss critical cases |
| Documentation | 8/10 | README good, code comments could be better |
| Code Quality | 7/10 | Readable, but error handling gaps |
| **Overall** | **7/10** | Excellent foundation; 3-4 critical fixes needed |

---

**Bottom Line**: You have a **solid foundation with excellent architecture**. The codebase demonstrates good understanding of system design principles. After fixing the 3 critical bugs (LRU cache, retriever AND logic, Optional import), this project will work correctly and meet all functional requirements. 🎯

