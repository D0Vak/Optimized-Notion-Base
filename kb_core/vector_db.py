"""Vector Database - SQLite (local dev) or PostgreSQL (Railway production)"""

import json
from typing import List, Dict, Optional
from .config import DB_PATH, DATABASE_URL
from .embeddings import EmbeddingGenerator

# True when DATABASE_URL is set (Railway environment)
_PG = bool(DATABASE_URL)

# SQL placeholder differs between backends
_PH = "%s" if _PG else "?"


def _connect():
    """Return a DB connection for the active backend."""
    if _PG:
        import psycopg2
        return psycopg2.connect(DATABASE_URL)
    else:
        import sqlite3
        return sqlite3.connect(str(DB_PATH))


class VectorDB:
    def __init__(self):
        self.embedding_gen = EmbeddingGenerator()
        self._init_db()

    def _init_db(self):
        id_col = "id SERIAL PRIMARY KEY" if _PG else "id INTEGER PRIMARY KEY AUTOINCREMENT"
        conn = _connect()
        cur = conn.cursor()
        cur.execute(f'''
            CREATE TABLE IF NOT EXISTS entries (
                {id_col},
                content TEXT NOT NULL,
                source TEXT,
                source_type TEXT DEFAULT 'manual',
                embedding TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_source ON entries(source)')
        conn.commit()
        conn.close()

    def add_entry(self, content: str, source: str = None,
                  source_type: str = 'manual', tags: str = None) -> int:
        if not content or not isinstance(content, str):
            raise ValueError("Content must be a non-empty string")

        embedding_json = json.dumps(self.embedding_gen.generate(content))
        ph = _PH
        conn = _connect()
        cur = conn.cursor()

        if _PG:
            cur.execute(
                f'INSERT INTO entries (content, source, source_type, embedding, tags)'
                f' VALUES ({ph},{ph},{ph},{ph},{ph}) RETURNING id',
                (content, source, source_type, embedding_json, tags)
            )
            entry_id = cur.fetchone()[0]
        else:
            cur.execute(
                f'INSERT INTO entries (content, source, source_type, embedding, tags)'
                f' VALUES ({ph},{ph},{ph},{ph},{ph})',
                (content, source, source_type, embedding_json, tags)
            )
            entry_id = cur.lastrowid

        conn.commit()
        conn.close()
        return entry_id

    def get_entry(self, entry_id: int) -> Optional[Dict]:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            f'SELECT id, content, source, source_type, tags, created_at'
            f' FROM entries WHERE id = {_PH}',
            (entry_id,)
        )
        row = cur.fetchone()
        conn.close()
        if row:
            return {
                'id': row[0], 'content': row[1], 'source': row[2],
                'source_type': row[3], 'tags': row[4], 'created_at': str(row[5])
            }
        return None

    def get_all_entries(self, limit: int = None) -> List[Dict]:
        conn = _connect()
        cur = conn.cursor()
        if limit:
            cur.execute(
                f'SELECT id, content, source, source_type, tags, created_at'
                f' FROM entries ORDER BY created_at DESC LIMIT {_PH}',
                (limit,)
            )
        else:
            cur.execute(
                'SELECT id, content, source, source_type, tags, created_at'
                ' FROM entries ORDER BY created_at DESC'
            )
        rows = cur.fetchall()
        conn.close()
        return [
            {
                'id': r[0], 'content': r[1], 'source': r[2],
                'source_type': r[3], 'tags': r[4], 'created_at': str(r[5])
            }
            for r in rows
        ]

    def get_embedding(self, entry_id: int) -> Optional[list]:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(f'SELECT embedding FROM entries WHERE id = {_PH}', (entry_id,))
        row = cur.fetchone()
        conn.close()
        if row and row[0]:
            return json.loads(row[0])
        return None

    def get_all_embeddings(self) -> List[Dict]:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(
            'SELECT id, content, embedding, source, source_type, tags FROM entries'
        )
        rows = cur.fetchall()
        conn.close()
        return [
            {
                'id': r[0], 'content': r[1], 'embedding': json.loads(r[2]),
                'source': r[3], 'source_type': r[4], 'tags': r[5]
            }
            for r in rows if r[2]
        ]

    def delete_entry(self, entry_id: int) -> bool:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(f'DELETE FROM entries WHERE id = {_PH}', (entry_id,))
        conn.commit()
        success = cur.rowcount > 0
        conn.close()
        return success

    def count_entries(self) -> int:
        conn = _connect()
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM entries')
        count = cur.fetchone()[0]
        conn.close()
        return count
