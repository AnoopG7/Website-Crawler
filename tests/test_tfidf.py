import pytest
import math
from src.ranker.tfidf import TFIDFScorer

@pytest.fixture
def scorer(tmp_path):
    from src.indexer.document_store import DocumentStore
    from src.indexer.inverted_index import InvertedIndex
    store = DocumentStore()
    idx = InvertedIndex()
    s = TFIDFScorer()
    s.store = store
    s.index = idx
    return s

def test_score_single_doc(scorer):
    from src.indexer.document_store import DocumentStore
    from src.indexer.inverted_index import InvertedIndex
    store = DocumentStore()
    idx = InvertedIndex()
    idx.add_document(1, ["python", "code"])
    store.add_document({"doc_id": 1, "url": "u", "title": "t", "content": "python code", "word_count": 2, "last_crawled": 0, "links": []})
    scorer.store = store
    scorer.index = idx
    score = scorer.score(1, ["python"])
    assert score > 0
