#!/usr/bin/env python3
"""
Test script to verify Gemini API setup
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("="*60)
print("Gemini API Configuration Test")
print("="*60)

if not api_key:
    print("\n❌ ERROR: GEMINI_API_KEY not found in .env file")
    print("\nSteps to fix:")
    print("1. Go to https://ai.google.dev/")
    print("2. Click 'Get API Key'")
    print("3. Create a new API key")
    print("4. Add to .env: GEMINI_API_KEY=your_key_here")
    exit(1)

print(f"\n✓ API Key found: {api_key[:10]}...{api_key[-10:]}")

# Test connection
try:
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    
    # Try to generate embeddings
    print("\nTesting embedding generation...")
    result = genai.embed_content(
        model="models/gemini-embedding-001",
        content="test"
    )
    
    embedding = result['embedding']
    print(f"✓ Embedding test successful!")
    print(f"  Embedding dimension: {len(embedding)}")
    
    # Try to generate text
    print("\nTesting text generation...")
    model = genai.GenerativeModel('models/gemini-2.5-flash')
    response = model.generate_content("Say 'Hello, Knowledge Base!'")
    print(f"✓ Text generation test successful!")
    print(f"  Response: {response.text}")
    
    print("\n" + "="*60)
    print("✓ All tests passed! API is configured correctly.")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\nTroubleshooting:")
    print("1. Verify API key is correct in .env")
    print("2. Check API key is not expired")
    print("3. Verify API is enabled in Google Cloud Console")
    print("4. Check internet connection")
    exit(1)
