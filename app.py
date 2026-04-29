"""
Knowledge Base Web Application
FastAPI backend serving the SPA frontend
"""

import os
import tempfile
import random as rand_module
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from kb_core.vector_db import VectorDB
from kb_core.search import SemanticSearch
from kb_core.ingestion import Ingestion
from kb_core.gemini_client import GeminiClient

app = FastAPI(title="Knowledge Base API")

# Shared singletons (initialized on first use)
_db: Optional[VectorDB] = None
_search: Optional[SemanticSearch] = None
_ingestion: Optional[Ingestion] = None
_gemini: Optional[GeminiClient] = None


def get_db() -> VectorDB:
    global _db
    if _db is None:
        _db = VectorDB()
    return _db


def get_search() -> SemanticSearch:
    global _search
    if _search is None:
        _search = SemanticSearch()
    return _search


def get_ingestion() -> Ingestion:
    global _ingestion
    if _ingestion is None:
        _ingestion = Ingestion()
    return _ingestion


def get_gemini() -> GeminiClient:
    global _gemini
    if _gemini is None:
        _gemini = GeminiClient()
    return _gemini


# ── Request models ──────────────────────────────────────────────────────────

class AddTextRequest(BaseModel):
    content: str
    tags: Optional[str] = None


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class AskRequest(BaseModel):
    question: str


class SummarizeRequest(BaseModel):
    topic: str


class ImportURLRequest(BaseModel):
    url: str
    tags: Optional[str] = None


# ── Static files & root ──────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def root():
    return FileResponse("static/index.html")


# ── Stats ────────────────────────────────────────────────────────────────────

@app.get("/api/stats")
def get_stats():
    db = get_db()
    count = db.count_entries()
    by_type: dict = {}
    if count > 0:
        for entry in db.get_all_entries():
            t = entry.get("source_type") or "unknown"
            by_type[t] = by_type.get(t, 0) + 1
    return {"total_entries": count, "by_type": by_type}


# ── Entries ──────────────────────────────────────────────────────────────────

@app.get("/api/entries/random")
def random_entry():
    db = get_db()
    entries = db.get_all_entries()
    if not entries:
        raise HTTPException(status_code=404, detail="No entries found")
    return rand_module.choice(entries)


@app.get("/api/entries")
def list_entries(limit: int = 20):
    db = get_db()
    return {"entries": db.get_all_entries(limit=limit)}


@app.get("/api/entries/{entry_id}")
def get_entry(entry_id: int):
    db = get_db()
    entry = db.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


@app.delete("/api/entries/{entry_id}")
def delete_entry(entry_id: int):
    db = get_db()
    success = db.delete_entry(entry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"success": True}


# ── Add ───────────────────────────────────────────────────────────────────────

@app.post("/api/add")
def add_text(request: AddTextRequest):
    if not request.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty")
    entry_id = get_ingestion().add_text(request.content.strip(), tags=request.tags)
    return {"id": entry_id, "success": True}


# ── Search ────────────────────────────────────────────────────────────────────

@app.post("/api/search")
def search(request: SearchRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    results = get_search().search(request.query, top_k=request.top_k)
    return {"results": results, "query": request.query}


# ── Ask AI ────────────────────────────────────────────────────────────────────

@app.post("/api/ask")
def ask(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    relevant = get_search().search(request.question, top_k=5)

    context = ""
    sources = []
    if relevant:
        context = "Here is relevant knowledge from the knowledge base:\n\n"
        for r in relevant:
            context += f"- {r['content']}\n"
            if r.get("source"):
                sources.append(r["source"])

    answer = get_gemini().generate_text(request.question, context or None)
    return {"answer": answer, "sources": list(set(sources)), "relevant_count": len(relevant)}


# ── Summarize ─────────────────────────────────────────────────────────────────

@app.post("/api/summarize")
def summarize(request: SummarizeRequest):
    if not request.topic.strip():
        raise HTTPException(status_code=400, detail="Topic cannot be empty")

    relevant = get_search().search(request.topic, top_k=5)
    if not relevant:
        raise HTTPException(status_code=404, detail="No relevant entries found")

    context = "\n".join(r["content"] for r in relevant)
    prompt = f"Summarize the following knowledge concisely:\n\n{context}"
    summary = get_gemini().generate_text(prompt)
    return {"summary": summary, "source_count": len(relevant)}


# ── Organize ──────────────────────────────────────────────────────────────────

@app.post("/api/organize")
def organize():
    db = get_db()
    entries = db.get_all_entries(limit=10)
    if not entries:
        raise HTTPException(status_code=404, detail="No entries to organize")

    preview = "Here are some entries:\n\n"
    for e in entries:
        preview += f"- {e['content'][:200].replace(chr(10), ' ')}...\n"

    prompt = f"""{preview}

Please suggest:
1. Possible tags or categories for these entries
2. How to better organize this knowledge base
3. Common themes or topics"""

    suggestions = get_gemini().generate_text(prompt)
    return {"suggestions": suggestions}


# ── Import URL ────────────────────────────────────────────────────────────────

@app.post("/api/import-url")
def import_url(request: ImportURLRequest):
    if not request.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty")
    try:
        entry_id = get_ingestion().import_from_url(request.url, tags=request.tags)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": entry_id, "success": True}


# ── Import File ───────────────────────────────────────────────────────────────

@app.post("/api/import-file")
async def import_file(
    file: UploadFile = File(...),
    tags: Optional[str] = Form(None),
    csv_column: Optional[str] = Form(None),
    csv_separate: str = Form("false"),
):
    ingestion = get_ingestion()
    suffix = Path(file.filename).suffix.lower()
    do_separate = csv_separate.lower() in ("true", "1", "yes", "on")

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        if suffix == ".csv":
            column = csv_column or "content"
            if do_separate:
                ids = ingestion.import_csv_rows_separate(tmp_path, column, tags=tags)
                return {"ids": ids, "count": len(ids), "success": True}
            else:
                entry_id = ingestion.import_csv_column(tmp_path, column, tags=tags)
                return {"id": entry_id, "count": 1, "success": True}
        elif suffix == ".md":
            entry_id = ingestion.import_markdown_file(tmp_path, tags=tags)
        else:
            entry_id = ingestion.import_text_file(tmp_path, tags=tags)
        return {"id": entry_id, "count": 1, "success": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.unlink(tmp_path)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
