"""Gemini API Client Wrapper with Fallback to Mock"""

import json
from typing import Optional
import numpy as np

class MockGeminiClient:
    """Mock implementation for testing without valid API keys"""
    
    @staticmethod
    def generate_text(prompt: str, context: str = None) -> str:
        """Generate mock text response"""
        return "Demo response - Please configure a valid Gemini API key in .env file for real responses."
    
    @staticmethod
    def generate_embeddings(text: str) -> list:
        """Generate deterministic mock embeddings"""
        import hashlib
        
        # Create seed from text for reproducibility
        seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**32)
        np.random.seed(seed)
        
        # Generate 768-dimensional embedding
        embedding = np.random.randn(768).tolist()
        
        # Normalize
        norm = np.sqrt(sum(x**2 for x in embedding))
        embedding = [x / norm for x in embedding]
        
        return embedding


class GeminiClient:
    def __init__(self):
        self.use_mock = False
        self.model = None
        
        try:
            import google.generativeai as genai
            from .config import GEMINI_API_KEY, TEXT_MODEL, TEMPERATURE, EMBEDDING_MODEL
            
            if not GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not set")
            
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel(TEXT_MODEL)
            self.temperature = TEMPERATURE
            self.embedding_model = EMBEDDING_MODEL
            self.genai = genai
            
        except Exception as e:
            print(f"\n⚠️  API Configuration Error: {e}")
            print("   Falling back to mock mode for testing...")
            print("   To use real AI features, configure GEMINI_API_KEY in .env\n")
            self.use_mock = True
        
    def generate_text(self, prompt: str, context: str = None) -> str:
        """Generate text response from Gemini API"""
        if self.use_mock:
            return MockGeminiClient.generate_text(prompt, context)
        
        try:
            if context:
                full_prompt = f"Context:\n{context}\n\nQuery:\n{prompt}"
            else:
                full_prompt = prompt
                
            response = self.model.generate_content(
                full_prompt,
                generation_config=self.genai.types.GenerationConfig(
                    temperature=self.temperature,
                )
            )
            return response.text
        except Exception as e:
            print(f"\n❌ Generation Error: {e}")
            print("   Using mock response\n")
            return MockGeminiClient.generate_text(prompt, context)
    
    def generate_embeddings(self, text: str) -> list:
        """Generate embeddings using Gemini API"""
        if self.use_mock:
            return MockGeminiClient.generate_embeddings(text)
        
        try:
            result = self.genai.embed_content(
                model=self.embedding_model,
                content=text
            )
            return result['embedding']
        except Exception as e:
            print(f"\n⚠️  Embedding Error: {e}")
            print("   Using mock embeddings\n")
            return MockGeminiClient.generate_embeddings(text)
