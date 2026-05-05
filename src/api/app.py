import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, send_file, send_from_directory
from src.searcher.searcher import Searcher
from src.searcher.autocomplete import Autocomplete
from src.crawler.crawler import Crawler
from src.indexer.indexer import Indexer
from functools import lru_cache

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs'))
searcher = Searcher()
autocomplete = Autocomplete()

@lru_cache(maxsize=100)
def cached_search(query: str, page: int):
    """Cache search results as JSON string (hashable) to avoid dict modification issues"""
    result = searcher.search(query, page=page)
    return json.dumps(result)

@app.route("/search", methods=["GET"])
def search():
    query = request.args.get("q", "")
    page = int(request.args.get("page", 0))
    if not query:
        return jsonify({"error": "Missing query parameter 'q'"}), 400
    result_json = cached_search(query, page)
    result = json.loads(result_json)  # Fresh dict each time
    for i, res in enumerate(result["results"], 1):
        res["rank"] = i
    return jsonify(result)

@app.route("/crawl", methods=["POST"])
def crawl():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    urls = request.json.get("urls", [])
    if not urls or not isinstance(urls, list):
        return jsonify({"error": "Missing or invalid 'urls' array"}), 400
    
    if len(urls) == 0:
        return jsonify({"error": "URLs array is empty"}), 400
    
    crawler = Crawler()
    docs = crawler.start_crawl(urls)
    indexer = Indexer()
    indexer.index_documents(docs)
    
    # Recompute PageRank after crawl
    from src.ranker.ranker import Ranker
    ranker = Ranker()
    ranker.pagerank.compute()
    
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

@app.route("/docs", methods=["GET"])
def docs():
    """Serve API documentation HTML"""
    # Go up 3 levels: app.py -> api -> src -> project_root, then into docs folder
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    docs_path = os.path.join(project_root, 'docs', 'api_documentation.html')
    return send_file(docs_path, mimetype='text/html')

@app.route("/", methods=["GET"])
def root():
    """Root endpoint - provides API overview"""
    return jsonify({
        "name": "Web Search Engine API",
        "version": "1.0",
        "description": "A scalable web search engine with crawling, indexing, and ranking capabilities",
        "endpoints": {
            "GET /": "This help message",
            "GET /search?q=<query>&page=0": "Search for documents matching query",
            "POST /crawl": "Start crawling with seed URLs (JSON body: {\"urls\": [...]})",
            "POST /recrawl": "Re-crawl stale documents (>7 days old)",
            "GET /suggest?q=<prefix>": "Get autocomplete suggestions for prefix",
            "GET /status": "Get index statistics",
            "GET /docs": "View full API documentation"
        },
        "documentation": "Visit /docs for full API documentation"
    })

if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    app.run(debug=True, port=8080)
