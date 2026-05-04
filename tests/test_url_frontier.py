import pytest
import time
from src.crawler.url_frontier import URLFrontier

@pytest.fixture
def frontier(tmp_path):
    path = tmp_path / "frontier.json"
    return URLFrontier(str(path))

def test_add_url(frontier):
    frontier.add_url("https://example.com", priority=1)
    assert frontier.size() == 1

def test_get_next_url(frontier):
    frontier.add_url("https://a.com", priority=0)
    frontier.add_url("https://b.com", priority=2)
    url = frontier.get_next_url()
    assert url == "https://a.com"

def test_mark_visited(frontier):
    frontier.add_url("https://example.com")
    url = frontier.get_next_url()
    frontier.mark_visited(url)
    assert frontier.is_empty()

def test_duplicate_not_added(frontier):
    frontier.add_url("https://example.com")
    frontier.add_url("https://example.com")
    assert frontier.size() <= 1

def test_persistence(tmp_path):
    path = str(tmp_path / "frontier.json")
    f1 = URLFrontier(path)
    f1.add_url("https://example.com")
    url = f1.get_next_url()
    f1.mark_visited(url)
    f2 = URLFrontier(path)
    assert f2.size() == 0
