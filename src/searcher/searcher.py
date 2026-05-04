from src.searcher.query_processor import QueryProcessor
from src.searcher.retriever import Retriever
from src.ranker.ranker import Ranker
from src.ranker.formatter import ResultFormatter

class Searcher:
    def __init__(self):
        self.processor = QueryProcessor()
        self.retriever = Retriever()
        self.ranker = Ranker()
        self.formatter = ResultFormatter()

    def search(self, query: str, page: int = 0, page_size: int = 10) -> dict:
        tokens = self.processor.process(query)
        if not tokens:
            return {"query": query, "total_results": 0, "page": page, "results": []}
        candidates = self.retriever.retrieve(tokens)
        ranked = self.ranker.rank(candidates, tokens)
        start = page * page_size
        end = start + page_size
        paginated = ranked[start:end]
        results = [self.formatter.format(doc_id, score) for doc_id, score in paginated]
        return {
            "query": query,
            "total_results": len(ranked),
            "page": page,
            "page_size": page_size,
            "results": results
        }
