from src.indexer.tokenizer import Tokenizer

class QueryProcessor:
    def __init__(self):
        self.tokenizer = Tokenizer()

    def process(self, query: str) -> list:
        return self.tokenizer.tokenize(query)
