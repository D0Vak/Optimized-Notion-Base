#!/usr/bin/env python3
"""
Personal Knowledge Base CLI
A lightweight AI-powered personal knowledge management system
"""

import argparse
import sys
from pathlib import Path

from kb_core.vector_db import VectorDB
from kb_core.search import SemanticSearch
from kb_core.ingestion import Ingestion
from kb_core.gemini_client import GeminiClient


def print_header():
    """Print welcome header"""
    print("\n" + "="*60)
    print("  📚 Personal Knowledge Base (PKB)")
    print("  AI-Powered Personal Knowledge Management")
    print("="*60 + "\n")


def cmd_add(args):
    """Add new entry from command line"""
    ingestion = Ingestion()
    
    if args.text:
        entry_id = ingestion.add_text(args.text, tags=args.tags)
        print(f"✓ Entry added (ID: {entry_id})")
    elif args.interactive:
        print("Enter your knowledge (press Enter twice to finish):")
        lines = []
        empty_count = 0
        while True:
            try:
                line = input()
                if line == "":
                    empty_count += 1
                    if empty_count >= 2:
                        break
                    lines.append(line)
                else:
                    empty_count = 0
                    lines.append(line)
            except EOFError:
                break
        
        text = "\n".join(lines[:-1]) if lines else ""
        if text.strip():
            entry_id = ingestion.add_text(text, tags=args.tags)
            print(f"✓ Entry added (ID: {entry_id})")
        else:
            print("✗ No content provided")
    else:
        print("Error: Use --text or --interactive")


def cmd_import_file(args):
    """Import from file"""
    ingestion = Ingestion()
    
    if args.directory:
        pattern = args.pattern or "*.md"
        entry_ids = ingestion.import_directory(args.file, pattern, tags=args.tags)
        print(f"✓ Imported {len(entry_ids)} files")
    elif args.file.endswith('.csv'):
        if args.separate:
            entry_ids = ingestion.import_csv_rows_separate(
                args.file, 
                args.column or 'content',
                tags=args.tags
            )
            print(f"✓ Imported {len(entry_ids)} CSV rows")
        else:
            entry_id = ingestion.import_csv_column(
                args.file,
                args.column or 'content',
                tags=args.tags
            )
            print(f"✓ CSV imported (ID: {entry_id})")
    elif args.file.endswith('.md'):
        entry_id = ingestion.import_markdown_file(args.file, tags=args.tags)
        print(f"✓ Markdown imported (ID: {entry_id})")
    else:
        entry_id = ingestion.import_text_file(args.file, tags=args.tags)
        print(f"✓ File imported (ID: {entry_id})")


def cmd_import_url(args):
    """Import from URL"""
    ingestion = Ingestion()
    
    entry_id = ingestion.import_from_url(args.url, tags=args.tags)
    print(f"✓ URL imported (ID: {entry_id})")


def cmd_list(args):
    """List all entries"""
    db = VectorDB()
    entries = db.get_all_entries(limit=args.limit)
    
    if not entries:
        print("No entries found")
        return
    
    print(f"\nFound {len(entries)} entries:\n")
    
    for entry in entries:
        content_preview = entry['content'][:100].replace('\n', ' ')
        if len(entry['content']) > 100:
            content_preview += "..."
        
        print(f"[{entry['id']}] {content_preview}")
        if entry['source']:
            print(f"    Source: {entry['source']}")
        if entry['tags']:
            print(f"    Tags: {entry['tags']}")
        print()


def cmd_search(args):
    """Search knowledge base"""
    search = SemanticSearch()
    results = search.search(args.query, top_k=args.limit)
    
    if not results:
        print(f"No results found for: {args.query}")
        return
    
    print(f"\nSearch results for: '{args.query}'\n")
    
    for i, result in enumerate(results, 1):
        content_preview = result['content'][:150].replace('\n', ' ')
        if len(result['content']) > 150:
            content_preview += "..."
        
        print(f"{i}. [ID: {result['id']}] Similarity: {result['similarity']:.2%}")
        print(f"   {content_preview}")
        if result['source']:
            print(f"   Source: {result['source']}")
        print()


def cmd_view(args):
    """View single entry"""
    db = VectorDB()
    entry = db.get_entry(args.id)
    
    if not entry:
        print(f"Entry {args.id} not found")
        return
    
    print(f"\n{'='*60}")
    print(f"Entry ID: {entry['id']}")
    print(f"Created: {entry['created_at']}")
    if entry['source']:
        print(f"Source: {entry['source']}")
    if entry['tags']:
        print(f"Tags: {entry['tags']}")
    print(f"{'='*60}\n")
    print(entry['content'])
    print(f"\n{'='*60}\n")


def cmd_ask(args):
    """Ask AI question with knowledge base context"""
    search = SemanticSearch()
    client = GeminiClient()
    
    # Search for relevant context
    relevant = search.search(args.query, top_k=5)
    
    # Build context
    context = ""
    sources = []
    
    if relevant:
        context = "Here is relevant knowledge from the base:\n\n"
        for result in relevant:
            context += f"- {result['content']}\n"
            if result['source']:
                sources.append(result['source'])
    
    # Generate answer
    print("\n🤖 Thinking...\n")
    answer = client.generate_text(args.query, context if context else None)
    
    print(f"Answer:\n{answer}\n")
    
    if sources:
        print(f"Sources:")
        for source in set(sources):
            print(f"  - {source}")
    print()


def cmd_summarize(args):
    """Summarize related entries"""
    search = SemanticSearch()
    client = GeminiClient()
    
    # Search for relevant entries
    relevant = search.search(args.query, top_k=5)
    
    if not relevant:
        print("No relevant entries found")
        return
    
    # Build context
    context = "\n".join([result['content'] for result in relevant])
    
    prompt = f"Summarize the following knowledge concisely:\n\n{context}"
    
    print("\n📝 Summarizing...\n")
    summary = client.generate_text(prompt)
    
    print(f"Summary:\n{summary}\n")


def cmd_organize(args):
    """Get suggestions for organizing/tagging entries"""
    db = VectorDB()
    client = GeminiClient()
    
    entries = db.get_all_entries(limit=10)
    
    if not entries:
        print("No entries to organize")
        return
    
    # Build content preview
    content_preview = "Here are some entries:\n\n"
    for entry in entries:
        preview = entry['content'][:200].replace('\n', ' ')
        content_preview += f"- {preview}...\n"
    
    prompt = f"""{content_preview}

Please suggest:
1. Possible tags or categories for these entries
2. How to better organize this knowledge base
3. Common themes or topics"""
    
    print("\n🏗️ Organizing suggestions...\n")
    suggestions = client.generate_text(prompt)
    
    print(f"Suggestions:\n{suggestions}\n")


def cmd_stats(args):
    """Show database statistics"""
    db = VectorDB()
    count = db.count_entries()
    
    print(f"\n📊 Knowledge Base Stats:")
    print(f"   Total entries: {count}")
    
    if count > 0:
        entries = db.get_all_entries()
        sources = {}
        types = {}
        
        for entry in entries:
            source = entry['source_type'] or 'unknown'
            types[source] = types.get(source, 0) + 1
        
        print(f"\n   By type:")
        for source_type, cnt in sorted(types.items()):
            print(f"     - {source_type}: {cnt}")
    
    print()


def cmd_random(args):
    """Show random entry"""
    import random
    
    db = VectorDB()
    entries = db.get_all_entries()
    
    if not entries:
        print("No entries found")
        return
    
    entry = random.choice(entries)
    cmd_view(type('obj', (object,), {'id': entry['id']})())


def main():
    """Main CLI entry point"""
    print_header()
    
    parser = argparse.ArgumentParser(
        description="Personal Knowledge Base - AI-powered personal knowledge management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Add text
  python kb.py add --text "I learned that X is important"
  
  # Import markdown
  python kb.py import-file research.md
  
  # Search knowledge
  python kb.py search "learning methods"
  
  # Ask question
  python kb.py ask "What methods are best for learning?"
  
  # View entry
  python kb.py view 1
  
  # Get summary
  python kb.py summarize "learning"
  
  # Stats
  python kb.py stats
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # add command
    add_parser = subparsers.add_parser('add', help='Add new entry')
    add_group = add_parser.add_mutually_exclusive_group(required=True)
    add_group.add_argument('--text', help='Text to add')
    add_group.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    add_parser.add_argument('--tags', help='Tags for entry')
    add_parser.set_defaults(func=cmd_add)
    
    # import-file command
    import_parser = subparsers.add_parser('import-file', help='Import from file')
    import_parser.add_argument('file', help='File path')
    import_parser.add_argument('--tags', help='Tags for entries')
    import_parser.add_argument('--column', help='CSV column name')
    import_parser.add_argument('--separate', action='store_true', help='Import CSV rows as separate entries')
    import_parser.add_argument('--directory', '-d', action='store_true', help='Import all files in directory')
    import_parser.add_argument('--pattern', help='File pattern for directory import (default: *.md)')
    import_parser.set_defaults(func=cmd_import_file)
    
    # import-url command
    url_parser = subparsers.add_parser('import-url', help='Import from URL')
    url_parser.add_argument('url', help='URL to fetch')
    url_parser.add_argument('--tags', help='Tags for entry')
    url_parser.set_defaults(func=cmd_import_url)
    
    # list command
    list_parser = subparsers.add_parser('list', help='List all entries')
    list_parser.add_argument('--limit', type=int, default=20, help='Limit results')
    list_parser.set_defaults(func=cmd_list)
    
    # search command
    search_parser = subparsers.add_parser('search', help='Search knowledge base')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--limit', type=int, default=5, help='Number of results')
    search_parser.set_defaults(func=cmd_search)
    
    # view command
    view_parser = subparsers.add_parser('view', help='View entry')
    view_parser.add_argument('id', type=int, help='Entry ID')
    view_parser.set_defaults(func=cmd_view)
    
    # ask command
    ask_parser = subparsers.add_parser('ask', help='Ask question with knowledge context')
    ask_parser.add_argument('query', help='Your question')
    ask_parser.set_defaults(func=cmd_ask)
    
    # summarize command
    summarize_parser = subparsers.add_parser('summarize', help='Summarize related knowledge')
    summarize_parser.add_argument('query', help='Topic to summarize')
    summarize_parser.set_defaults(func=cmd_summarize)
    
    # organize command
    org_parser = subparsers.add_parser('organize', help='Get organization suggestions')
    org_parser.set_defaults(func=cmd_organize)
    
    # stats command
    stats_parser = subparsers.add_parser('stats', help='Show database statistics')
    stats_parser.set_defaults(func=cmd_stats)
    
    # random command
    random_parser = subparsers.add_parser('random', help='Show random entry')
    random_parser.set_defaults(func=cmd_random)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        args.func(args)
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
