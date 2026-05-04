from src.indexer.tokenizer import Tokenizer
from src.indexer.inverted_index import InvertedIndex
from src.indexer.document_store import DocumentStore

class Indexer:
    def __init__(self):
        self.tokenizer = Tokenizer()
        self.inverted_index = InvertedIndex()
        self.document_store = DocumentStore()

    def index_documents(self, documents: list) -> None:
        for doc in documents:
            self.document_store.add_document(doc)
            tokens = self.tokenizer.tokenize(doc["content"])
            self.inverted_index.add_document(doc["doc_id"], tokens)
        self.inverted_index.save()

    def incremental_index(self, new_doc: dict) -> None:
        self.document_store.add_document(new_doc)
        tokens = self.tokenizer.tokenize(new_doc["content"])
        self.inverted_index.add_document(new_doc["doc_id"], tokens)
        self.inverted_index.save()
