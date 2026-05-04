import sqlite3
import time
from config.config import index_config

class DocumentStore:
    def __init__(self):
        self.db_path = index_config.document_db_path
        self._init_db()

    def _init_db(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                doc_id INTEGER PRIMARY KEY,
                url TEXT UNIQUE,
                title TEXT,
                content TEXT,
                word_count INTEGER,
                last_crawled REAL
            )
        """)
        conn.commit()
        conn.close()

    def add_document(self, doc: dict) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO documents 
                (doc_id, url, title, content, word_count, last_crawled)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                doc["doc_id"],
                doc["url"],
                doc["title"],
                doc["content"],
                len(doc["content"].split()),
                doc["last_crawled"]
            ))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    def get_document(self, doc_id: int) -> dict:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM documents WHERE doc_id = ?", (doc_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                "doc_id": row[0],
                "url": row[1],
                "title": row[2],
                "content": row[3],
                "word_count": row[4],
                "last_crawled": row[5]
            }
        return None

    def get_all_documents(self) -> list:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM documents")
        rows = cursor.fetchall()
        conn.close()
        return [{
            "doc_id": r[0],
            "url": r[1],
            "title": r[2],
            "content": r[3],
            "word_count": r[4],
            "last_crawled": r[5]
        } for r in rows]

    def get_total_docs(self) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM documents")
        count = cursor.fetchone()[0]
        conn.close()
        return count
