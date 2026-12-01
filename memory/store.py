import sqlite3
from pathlib import Path
from contextlib import contextmanager


class MemoryStore:

    def __init__(self, db_path=None):
        root = Path(__file__).resolve().parent.parent

        self.db_path = (
            Path(db_path) if db_path
            else root / "data" / "memory.db"
        )

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def initialize(self):
        with self.connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL UNIQUE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def remember(self, content):
        content = content.strip()

        if not content or len(content) > 300:
            raise ValueError(
                "El recuerdo debe tener entre 1 y 300 caracteres."
            )

        with self.connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO memories (content) VALUES (?)",
                (content,)
            )

    def list_memories(self, limit=None):
        query = """
            SELECT id, content, created_at
            FROM memories
            ORDER BY id DESC
        """

        params = ()

        if limit is not None:
            query += " LIMIT ?"
            params = (limit,)

        with self.connection() as conn:
            return [
                dict(row)
                for row in conn.execute(query, params)
            ]

    def forget(self, memory_id):
        with self.connection() as conn:
            cursor = conn.execute(
                "DELETE FROM memories WHERE id = ?",
                (memory_id,)
            )

            return cursor.rowcount > 0
