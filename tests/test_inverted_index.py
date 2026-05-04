import pytest
import json
import tempfile
from src.indexer.inverted_index import InvertedIndex

@pytest.fixture
def index(tmp_path):
    path = str(tmp_path / "index.json")
    idx = InvertedIndex()
    idx.index = {}
    idx._save = lambda: None
    return idx

def test_add_document(index):
    tokens = ["hello", "world", "hello"]
    index.add_document(1, tokens)
    entries = index.get_documents("hello")
    assert len(entries) == 1
    assert entries[0]["doc_id"] == 1
    assert entries[0]["frequency"] == 2

def test_get_nonexistent_term(index):
    assert index.get_documents("nonexistent") == []

def test_multiple_docs_same_term(index):
    index.add_document(1, ["python", "code"])
    index.add_document(2, ["python", "test"])
    entries = index.get_documents("python")
    assert len(entries) == 2
