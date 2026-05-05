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
        
        # Binary search for start position
        left, right = 0, len(terms)
        while left < right:
            mid = (left + right) // 2
            if terms[mid] < prefix:
                left = mid + 1
            else:
                right = mid
        
        # Collect matching terms
        suggestions = []
        for i in range(left, len(terms)):
            if terms[i].startswith(prefix):
                suggestions.append(terms[i])
                if len(suggestions) >= limit:
                    break
            else:
                break
        return suggestions
