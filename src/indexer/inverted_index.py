import json
from collections import defaultdict
from config.config import index_config

class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(list)
        self._load()

    def add_document(self, doc_id: int, tokens: list) -> None:
        # Remove any existing entries for this doc_id to prevent duplicates
        for term, entries in list(self.index.items()):
            self.index[term] = [e for e in entries if e["doc_id"] != doc_id]
            if not self.index[term]:  # Remove empty term entries
                del self.index[term]
        
        term_freq = defaultdict(int)
        term_positions = defaultdict(list)
        for pos, token in enumerate(tokens):
            term_freq[token] += 1
            term_positions[token].append(pos)
        for term, freq in term_freq.items():
            if term not in self.index:
                self.index[term] = []
            self.index[term].append({
                "doc_id": doc_id,
                "frequency": freq,
                "positions": term_positions[term]
            })

    def get_documents(self, term: str) -> list:
        return self.index.get(term, [])

    def get_all_terms(self) -> list:
        return list(self.index.keys())

    def save(self) -> None:
        serializable = {k: v for k, v in self.index.items()}
        with open(index_config.index_path, "w") as f:
            json.dump(serializable, f)

    def _load(self) -> None:
        try:
            with open(index_config.index_path, "r") as f:
                data = json.load(f)
            self.index = defaultdict(list, data)
        except FileNotFoundError:
            pass
