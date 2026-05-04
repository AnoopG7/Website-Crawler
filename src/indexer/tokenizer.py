import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from config.config import index_config

try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords")

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")

class Tokenizer:
    def __init__(self):
        self.stop_words = set(stopwords.words("english"))
        self.stemmer = PorterStemmer() if index_config.use_stemming else None

    def tokenize(self, text: str) -> list:
        text = text.lower()
        tokens = re.findall(r"\b[a-z]+\b", text)
        tokens = [t for t in tokens if t not in self.stop_words]
        if self.stemmer:
            tokens = [self.stemmer.stem(t) for t in tokens]
        return tokens
