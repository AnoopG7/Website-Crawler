from src.indexer.inverted_index import InvertedIndex

class Autocomplete:
    def __init__(self):
        self.index = InvertedIndex()
        self._terms = None

    def _get_terms(self):
        if self._terms is None:
            self._terms = sorted(self.index.get_all_terms())
        return self._terms

    def suggest(self, prefix: str, limit: int = 5) -> list:
        prefix = prefix.lower()
        terms = self._get_terms()
        suggestions = []
        for term in terms:
            if term.startswith(prefix):
                suggestions.append(term)
                if len(suggestions) >= limit:
                    break
        return suggestions
