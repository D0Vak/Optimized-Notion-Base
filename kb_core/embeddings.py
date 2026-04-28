"""Embedding Generation Module"""

from .gemini_client import GeminiClient
from .config import EMBEDDING_MODEL, EMBEDDING_DIMENSION

class EmbeddingGenerator:
    def __init__(self):
        self.client = GeminiClient()
        self.model = EMBEDDING_MODEL
        self.dimension = EMBEDDING_DIMENSION
    
    def generate(self, text: str) -> list:
        """Generate embeddings for text"""
        if not text or not isinstance(text, str):
            raise ValueError("Text must be a non-empty string")
        
        # Truncate text if too long (Gemini has limits)
        max_length = 10000
        if len(text) > max_length:
            text = text[:max_length]
        
        embeddings = self.client.generate_embeddings(text)
        return embeddings
    
    def generate_batch(self, texts: list) -> list:
        """Generate embeddings for multiple texts"""
        embeddings = []
        for text in texts:
            emb = self.generate(text)
            embeddings.append(emb)
        return embeddings
