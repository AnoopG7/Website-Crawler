import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from src.searcher.searcher import Searcher
from src.searcher.autocomplete import Autocomplete
from src.crawler.crawler import Crawler
from src.indexer.indexer import Indexer
from functools import lru_cache

app = Flask(__name__)
searcher = Searcher()
autocomplete = Autocomplete()

@lru_cache(maxsize=100)
def cached_search(query: str, page: int):
    return searcher.search(query, page=page)

@app.route("/search", methods=["GET"])
def search():
    query = request.args.get("q", "")
    page = int(request.args.get("page", 0))
    if not query:
        return jsonify({"error": "Missing query parameter 'q'"}), 400
    result = cached_search(query, page)
    for i, res in enumerate(result["results"], 1):
        res["rank"] = i
    return jsonify(result)

@app.route("/crawl", methods=["POST"])
def crawl():
    urls = request.json.get("urls", []) if request.is_json else []
    crawler = Crawler()
    docs = crawler.start_crawl(urls if urls else None)
    indexer = Indexer()
    indexer.index_documents(docs)
    return jsonify({
        "status": "completed",
        "pages_crawled": len(docs),
        "message": "Index updated"
    })

@app.route("/status", methods=["GET"])
def status():
    from src.indexer.document_store import DocumentStore
    from src.indexer.inverted_index import InvertedIndex
    store = DocumentStore()
    index = InvertedIndex()
    return jsonify({
        "total_documents": store.get_total_docs(),
        "total_terms": len(index.get_all_terms()),
        "index_path": "data/inverted_index.json"
    })

@app.route("/recrawl", methods=["POST"])
def recrawl():
    from src.crawler.incremental import IncrementalCrawler
    crawler = IncrementalCrawler(stale_days=7)
    new_docs = crawler.re_crawl_stale()
    return jsonify({
        "status": "completed",
        "pages_recrawled": len(new_docs),
        "message": "Stale pages updated"
    })

@app.route("/suggest", methods=["GET"])
def suggest():
    query = request.args.get("q", "")
    if not query:
        return jsonify({"suggestions": []})
    suggestions = autocomplete.suggest(query, limit=5)
    return jsonify({"query": query, "suggestions": suggestions})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
