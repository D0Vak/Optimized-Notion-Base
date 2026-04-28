"""Vector Database - SQLite with embeddings storage"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
from .config import DB_PATH
from .embeddings import EmbeddingGenerator

class VectorDB:
    def __init__(self):
        self.db_path = DB_PATH
        self.embedding_gen = EmbeddingGenerator()
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize SQLite database with schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                source TEXT,
                source_type TEXT DEFAULT 'manual',
                embedding TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index on source for faster lookups
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_source ON entries(source)
        ''')
        
        conn.commit()
        conn.close()
    
    def add_entry(self, content: str, source: str = None, source_type: str = 'manual', tags: str = None) -> int:
        """Add new entry to database with embeddings"""
        if not content or not isinstance(content, str):
            raise ValueError("Content must be a non-empty string")
        
        # Generate embeddings
        embedding = self.embedding_gen.generate(content)
        embedding_json = json.dumps(embedding)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO entries (content, source, source_type, embedding, tags)
            VALUES (?, ?, ?, ?, ?)
        ''', (content, source, source_type, embedding_json, tags))
        
        conn.commit()
        entry_id = cursor.lastrowid
        conn.close()
        
        return entry_id
    
    def get_entry(self, entry_id: int) -> Optional[Dict]:
        """Get single entry by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, content, source, source_type, tags, created_at
            FROM entries WHERE id = ?
        ''', (entry_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'content': row[1],
                'source': row[2],
                'source_type': row[3],
                'tags': row[4],
                'created_at': row[5]
            }
        return None
    
    def get_all_entries(self, limit: int = None) -> List[Dict]:
        """Get all entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if limit:
            cursor.execute('''
                SELECT id, content, source, source_type, tags, created_at
                FROM entries ORDER BY created_at DESC LIMIT ?
            ''', (limit,))
        else:
            cursor.execute('''
                SELECT id, content, source, source_type, tags, created_at
                FROM entries ORDER BY created_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        entries = []
        for row in rows:
            entries.append({
                'id': row[0],
                'content': row[1],
                'source': row[2],
                'source_type': row[3],
                'tags': row[4],
                'created_at': row[5]
            })
        
        return entries
    
    def get_embedding(self, entry_id: int) -> Optional[list]:
        """Get embeddings for entry"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT embedding FROM entries WHERE id = ?', (entry_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0]:
            return json.loads(row[0])
        return None
    
    def get_all_embeddings(self) -> List[Dict]:
        """Get all embeddings with metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, content, embedding, source, source_type, tags
            FROM entries
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        result = []
        for row in rows:
            if row[2]:  # if embedding exists
                result.append({
                    'id': row[0],
                    'content': row[1],
                    'embedding': json.loads(row[2]),
                    'source': row[3],
                    'source_type': row[4],
                    'tags': row[5]
                })
        
        return result
    
    def delete_entry(self, entry_id: int) -> bool:
        """Delete entry"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM entries WHERE id = ?', (entry_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    def count_entries(self) -> int:
        """Count total entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM entries')
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
