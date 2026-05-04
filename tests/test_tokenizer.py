import pytest
from src.indexer.tokenizer import Tokenizer

@pytest.fixture
def tokenizer():
    return Tokenizer()

def test_tokenize_basic(tokenizer):
    tokens = tokenizer.tokenize("Hello world from Python")
    assert "hello" in tokens
    assert "world" in tokens
    assert "from" not in tokens  # stopword
    assert "python" in tokens

def test_tokenize_stopwords(tokenizer):
    tokens = tokenizer.tokenize("the and is are good")
    assert "good" in tokens
    assert "the" not in tokens

def test_tokenize_special_chars(tokenizer):
    tokens = tokenizer.tokenize("Hello, world! This is a test.")
    assert "hello" in tokens
    assert "world" in tokens
    assert "," not in tokens
