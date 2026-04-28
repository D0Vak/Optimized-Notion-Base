# 🎉 Personal Knowledge Base (PKB) - Setup Complete!

## ✅ System Status

Your **個人最適化AI知識データベース** (Personal Optimized AI Knowledge Database) is now ready to use!

### What Was Built

A lightweight, self-hosted CLI-based personal knowledge management system that lets you:
- 📝 Store knowledge from multiple sources (text, files, URLs, CSV)
- 🔍 Search semantically through your knowledge with AI
- 💬 Ask questions and get AI-powered answers with your knowledge context
- 📊 Organize and summarize your research
- 🏷️ Tag and categorize information

---

## 🚀 Quick Start

### 1. Get a Valid Gemini API Key

**⚠️ IMPORTANT**: Your current API key appears to be invalid. Please regenerate it:

1. Go to [Google AI Studio](https://ai.google.dev/)
2. Click **"Get API Key"** → **"Create new API key"**
3. **Copy the new key** (don't screenshot!)
4. Update your `.env` file:
   ```
   GEMINI_API_KEY=your_new_key_here
   ```

**Once you have a valid key, the system will use real Gemini API instead of mock mode.**

### 2. Add Your Knowledge

```bash
# Add text directly
python kb.py add --text "Something I learned today..."

# Add from file
python kb.py import-file my_notes.md --tags "research,important"

# Add from CSV
python kb.py import-file data.csv --column notes

# Add from URL
python kb.py import-url https://example.com/article

# Interactive mode
python kb.py add --interactive
```

### 3. Search & Ask

```bash
# Semantic search
python kb.py search "machine learning concepts"

# Ask AI questions with knowledge context
python kb.py ask "What's the relationship between X and Y in my notes?"

# Summarize related knowledge
python kb.py summarize "your topic"
```

### 4. Browse & Manage

```bash
python kb.py list          # List all entries
python kb.py view 1        # View entry #1
python kb.py stats         # Show statistics
python kb.py organize      # Get organization suggestions
python kb.py random        # Get random entry
```

---

## 📁 Project Structure

```
Optimized-Notion-Base/
├── kb.py                          # Main CLI (start here!)
├── requirements.txt               # Dependencies
├── .env                          # API configuration
├── test_api.py                   # API test tool
├── example_notes.md              # Example data
│
├── kb_core/
│   ├── __init__.py
│   ├── config.py                 # Settings
│   ├── gemini_client.py          # API client + mock fallback
│   ├── embeddings.py             # Embedding generation
│   ├── vector_db.py              # SQLite + embeddings DB
│   ├── search.py                 # Semantic search
│   └── ingestion.py              # Data import
│
└── data/
    └── knowledge_base.db         # Your knowledge (auto-created)
```

---

## 🎯 Key Features

### Multiple Data Sources
- ✅ Direct text input
- ✅ Markdown & text files
- ✅ CSV/spreadsheet data
- ✅ URLs and web content
- ✅ Batch directory import

### AI Capabilities (via Gemini)
- ✅ Semantic search (find related knowledge)
- ✅ Q&A with context
- ✅ Summarization
- ✅ Organization suggestions
- ✅ Multi-mode chat (ask, summarize, organize, learn)

### Data Management
- ✅ Tag/categorize entries
- ✅ View entry details
- ✅ Search by source
- ✅ Database statistics
- ✅ Random entry review

---

## 📚 Example Workflows

### Research Management
```bash
# Import your research papers
python kb.py import-file paper1.md --tags "research,AI"
python kb.py import-file paper2.md --tags "research,ML"

# Find related work
python kb.py search "attention mechanisms"

# Synthesize ideas
python kb.py ask "How do my papers connect?"
```

### Study Notes
```bash
# Add lecture notes
python kb.py import-file lecture.md --tags "class,2024"

# Review related concepts
python kb.py search "concept name"

# Get summary for exam prep
python kb.py summarize "exam topic"
```

### Personal Learning Log
```bash
# Quick entry
python kb.py add --text "Today I learned about..."

# Search for learning patterns
python kb.py search "learning method"

# Get suggestions for organizing
python kb.py organize
```

---

## 🔧 Troubleshooting

### "API Key not valid"
→ Regenerate your API key in Google AI Studio

### "No module named..."
→ Run: `pip install -r requirements.txt`

### Search returns no results
→ This is normal in mock mode. Use a valid API key for real semantic search.

### Slow performance
→ First embedding generation (~2-3 sec) is slower. Subsequent searches are faster.

---

## ⚙️ Configuration

Edit `kb_core/config.py` to customize:

```python
SEARCH_TOP_K = 5              # Number of search results
SIMILARITY_THRESHOLD = 0.3    # Minimum relevance score
TEMPERATURE = 0.7            # AI creativity (0-1)
```

---

## 🌟 Next Steps

1. **Get valid API key** → Update `.env`
2. **Test with sample data** → `python kb.py list`
3. **Start adding your knowledge** → Import your Notion notes, research, etc.
4. **Try search & Q&A** → See AI understand your knowledge
5. **Expand usage** → Add more sources (URLs, files, manual notes)

---

## 💡 Pro Tips

- **Batch import**: Import entire folder of notes with `kb.py import-file ./folder -d`
- **Tag system**: Use consistent tags for better organization
- **Database backup**: `.env` and `data/knowledge_base.db` are your critical files
- **CLI help**: `python kb.py -h` or `python kb.py search -h` for full command options
- **Mix sources**: Combine manual input, files, URLs, CSV all in one knowledge base

---

## 📝 Command Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `add --text` | Add knowledge directly | `kb.py add --text "..."`|
| `add --interactive` | Interactive input | `kb.py add -i` |
| `import-file` | Import file | `kb.py import-file notes.md` |
| `import-url` | Import from URL | `kb.py import-url https://...` |
| `search` | Semantic search | `kb.py search "topic"` |
| `ask` | Q&A with context | `kb.py ask "question?"` |
| `summarize` | Summarize knowledge | `kb.py summarize "topic"` |
| `list` | Show all entries | `kb.py list` |
| `view` | View entry details | `kb.py view 1` |
| `stats` | Database stats | `kb.py stats` |
| `organize` | Get suggestions | `kb.py organize` |
| `random` | Random entry | `kb.py random` |

---

## 🎓 What This Enables

✨ **Centralized Knowledge Hub**
- All your learning in one searchable place
- Your personal AI that understands your knowledge

✨ **Smart Organization**
- Auto-discovered patterns and connections
- AI suggestions for categorization

✨ **Learning Amplification**
- Synthesize ideas across your knowledge
- Generate study materials on demand
- Ask complex questions about your learning

✨ **Personal Research Companion**
- Connect dots between papers, notes, ideas
- Summarize large amounts of content
- Interactive exploration of your knowledge

---

## 🔐 Security & Privacy

✅ **All data is local**
- Knowledge stored in local SQLite database
- No cloud backup (unless you set it up)
- Only API calls go to Google (for embeddings/LLM)

⚠️ **Keep API key safe**
- Don't share `.env` file
- Don't screenshot API keys
- Regenerate if exposed

---

## 📞 Support

- Check [Google AI Studio](https://ai.google.dev/) for API setup
- Review `README.md` for detailed documentation
- Use `python kb.py -h` for command help

---

## 🎉 You're All Set!

Your **個人最適化知識データベース** is ready. Next step:
1. Generate a valid API key
2. Update `.env`
3. Start building your personal knowledge base!

Happy learning! 🚀
