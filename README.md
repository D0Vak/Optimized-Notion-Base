# Personal Knowledge Base (PKB)

A lightweight AI-powered personal knowledge management system built with Python and Google Gemini API.

## Features

✨ **Core Features**
- 📝 Add knowledge from multiple sources (text, files, URLs, CSV)
- 🔍 Semantic search using AI embeddings
- 💬 AI-powered Q&A with context from your knowledge base
- 📊 Automatic summarization and organization suggestions
- 🏷️ Tag and categorize your knowledge

✨ **Supported Data Sources**
- 📄 Markdown & Text files
- 📊 CSV/Spreadsheet data
- 🌐 URLs and web content
- ⌨️ Manual text input

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up .env with your Gemini API key
# .env should contain: GEMINI_API_KEY=your_key_here
```

### 2. First Time Setup

```bash
# Test the setup
python kb.py stats

# You should see: Total entries: 0
```

### 3. Add Knowledge

```bash
# Add text directly
python kb.py add --text "Machine learning is a subset of AI that focuses on learning from data"

# Add from markdown file
python kb.py import-file notes.md

# Add from CSV
python kb.py import-file data.csv --column topic

# Add from URL
python kb.py import-url https://example.com/article

# Interactive mode
python kb.py add --interactive
```

### 4. Search & Ask Questions

```bash
# Search your knowledge base
python kb.py search "What is machine learning?"

# Ask a question with AI
python kb.py ask "What are the main differences between ML and AI?"

# Get summary
python kb.py summarize "machine learning"
```

### 5. Browse & Manage

```bash
# List all entries
python kb.py list

# View specific entry
python kb.py view 1

# Get stats
python kb.py stats

# Get suggestions for organizing
python kb.py organize

# Random entry for review
python kb.py random
```

## Commands Reference

### Data Ingestion

| Command | Usage | Example |
|---------|-------|---------|
| `add --text` | Add text directly | `python kb.py add --text "..."` |
| `add --interactive` | Interactive input | `python kb.py add --interactive` |
| `import-file` | Import from file | `python kb.py import-file notes.md` |
| `import-file --directory` | Import dir | `python kb.py import-file ./notes -d` |
| `import-url` | Import from URL | `python kb.py import-url https://...` |

### Search & Query

| Command | Usage | Example |
|---------|-------|---------|
| `search` | Semantic search | `python kb.py search "topic"` |
| `ask` | Q&A with context | `python kb.py ask "question?"` |
| `summarize` | Summarize knowledge | `python kb.py summarize "topic"` |
| `organize` | Get suggestions | `python kb.py organize` |

### Browse & Manage

| Command | Usage | Example |
|---------|-------|---------|
| `list` | List entries | `python kb.py list --limit 20` |
| `view` | View entry | `python kb.py view 1` |
| `stats` | Show stats | `python kb.py stats` |
| `random` | Random entry | `python kb.py random` |

## Project Structure

```
Optimized-Notion-Base/
├── kb.py                 # Main CLI
├── requirements.txt      # Dependencies
├── .env                  # API keys (your local config)
│
├── kb_core/              # Core modules
│   ├── __init__.py
│   ├── config.py         # Settings
│   ├── gemini_client.py  # Gemini API wrapper
│   ├── embeddings.py     # Embedding generation
│   ├── vector_db.py      # Vector database (SQLite)
│   ├── search.py         # Semantic search
│   └── ingestion.py      # Data import
│
└── data/
    └── knowledge_base.db # SQLite database (auto-created)
```

## API Configuration

### Get Gemini API Key (Free)

1. Go to [Google AI Studio](https://ai.google.dev/)
2. Click "Get API Key"
3. Create new API key
4. Copy key to `.env`:
   ```
   GEMINI_API_KEY=your_key_here
   ```

## Configuration

Edit `kb_core/config.py` to customize:

```python
SEARCH_TOP_K = 5              # Number of search results
SIMILARITY_THRESHOLD = 0.3    # Minimum similarity score
TEMPERATURE = 0.7            # AI creativity level (0-1)
```

## Examples

### Building a Study Database

```bash
# Add your lecture notes
python kb.py import-file lectures/math_101.md --tags "math,linear-algebra"
python kb.py import-file lectures/physics_101.md --tags "physics"

# Search related concepts
python kb.py search "eigenvalues"

# Summarize for exam prep
python kb.py summarize "linear algebra"

# Ask practice questions
python kb.py ask "What is the relationship between eigenvalues and eigenvectors?"
```

### Research Notes Management

```bash
# Import research papers
python kb.py import-url https://arxiv.org/pdf/paper.pdf
python kb.py import-file research_notes.md --tags "research,AI"

# Find related work
python kb.py search "attention mechanism"

# Get synthesis
python kb.py ask "How does attention mechanism relate to my other research?"
```

## Troubleshooting

### "GEMINI_API_KEY not found"
- Check `.env` file exists in project root
- Verify key is correct in `.env`

### "No module named 'google.generativeai'"
```bash
pip install --upgrade google-generativeai
```

### Slow searches
- Consider limiting to fewer top results: `--limit 3`
- The first search will be slower as embeddings are generated

### "pandas" import error
```bash
pip install pandas
```

## Performance Notes

- **First embedding generation**: ~2-3 seconds (one-time per entry)
- **Search query**: ~1-2 seconds
- **AI response**: ~5-10 seconds depending on context

## Future Enhancements

- [ ] Web interface (Flask/React)
- [ ] Batch embedding for faster import
- [ ] Advanced filtering (date, source type, tags)
- [ ] Export to multiple formats (PDF, HTML, JSON)
- [ ] Sync with cloud storage
- [ ] Spaced repetition for learning

## Limitations

- Personal use (no multi-user support)
- ~500 entries recommended for best performance
- Requires internet for Gemini API
- SQLite local storage

## License

Personal use only

## Contributing

This is a personal project. Feel free to fork and customize for your needs!