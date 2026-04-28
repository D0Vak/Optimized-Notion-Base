"""Semantic Search Module"""

import numpy as np
from typing import List, Dict
from .vector_db import VectorDB
from .embeddings import EmbeddingGenerator
from .config import SEARCH_TOP_K, SIMILARITY_THRESHOLD

class SemanticSearch:
    def __init__(self):
        self.db = VectorDB()
        self.embedding_gen = EmbeddingGenerator()
    
    def cosine_similarity(self, vec1: list, vec2: list) -> float:
        """Calculate cosine similarity between two vectors"""
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        
        if norm_v1 == 0 or norm_v2 == 0:
            return 0
        
        return dot_product / (norm_v1 * norm_v2)
    
    def search(self, query: str, top_k: int = SEARCH_TOP_K) -> List[Dict]:
        """Search knowledge base by semantic similarity"""
        if not query or not isinstance(query, str):
            raise ValueError("Query must be a non-empty string")
        
        # Generate query embedding
        query_embedding = self.embedding_gen.generate(query)
        
        # Get all entries with embeddings
        all_entries = self.db.get_all_embeddings()
        
        if not all_entries:
            return []
        
        # Calculate similarities
        results = []
        for entry in all_entries:
            similarity = self.cosine_similarity(query_embedding, entry['embedding'])
            
            if similarity >= SIMILARITY_THRESHOLD:
                results.append({
                    'id': entry['id'],
                    'content': entry['content'],
                    'source': entry['source'],
                    'source_type': entry['source_type'],
                    'tags': entry['tags'],
                    'similarity': float(similarity)
                })
        
        # Sort by similarity (highest first)
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results[:top_k]
    
    def search_by_source(self, source: str) -> List[Dict]:
        """Search entries by source"""
        conn = self.db.db_path.parent.parent / 'sqlite_connection'
        import sqlite3
        
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, content, source, source_type, tags
            FROM entries WHERE source LIKE ?
        ''', (f'%{source}%',))
        
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                'id': row[0],
                'content': row[1],
                'source': row[2],
                'source_type': row[3],
                'tags': row[4]
            })
        
        return results
