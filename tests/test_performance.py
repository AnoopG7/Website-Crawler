import time
import pytest
from src.searcher.searcher import Searcher
from src.indexer.document_store import DocumentStore

def test_search_latency():
    """Verify search latency is under 200ms as per non-functional requirements"""
    searcher = Searcher()
    start = time.time()
    result = searcher.search("example")
    elapsed = (time.time() - start) * 1000  # ms
    assert elapsed < 200, f"Search took {elapsed:.2f}ms, should be <200ms"
    print(f"Search latency: {elapsed:.2f}ms")

def test_cached_search_latency():
    """Verify cached searches are fast"""
    searcher = Searcher()
    searcher.search("example")
    start = time.time()
    result = searcher.search("example")
    elapsed = (time.time() - start) * 1000
    assert elapsed < 50, f"Cached search took {elapsed:.2f}ms"
    print(f"Cached search latency: {elapsed:.2f}ms")

def test_index_size_reasonable():
    """Check index size is reasonable for crawled pages"""
    import os
    store = DocumentStore()
    total_docs = store.get_total_docs()
    if total_docs > 0 and os.path.exists("data/inverted_index.json"):
        size_mb = os.path.getsize("data/inverted_index.json") / (1024 * 1024)
        print(f"Index size: {size_mb:.2f}MB for {total_docs} documents")
        assert size_mb < 100, "Index too large"
