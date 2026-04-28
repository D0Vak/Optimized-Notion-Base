"""Data Ingestion Module - Import from various sources"""

import os
import requests
from pathlib import Path
from typing import Optional
from .vector_db import VectorDB

class Ingestion:
    def __init__(self):
        self.db = VectorDB()
    
    def add_text(self, text: str, tags: str = None) -> int:
        """Add raw text entry"""
        return self.db.add_entry(
            content=text,
            source="manual_input",
            source_type="text",
            tags=tags
        )
    
    def import_markdown_file(self, file_path: str, tags: str = None) -> int:
        """Import single markdown file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return self.db.add_entry(
            content=content,
            source=file_path,
            source_type="markdown",
            tags=tags
        )
    
    def import_text_file(self, file_path: str, tags: str = None) -> int:
        """Import plain text file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return self.db.add_entry(
            content=content,
            source=file_path,
            source_type="text",
            tags=tags
        )
    
    def import_csv_column(self, file_path: str, column_name: str, tags: str = None) -> int:
        """Import content from specific CSV column"""
        try:
            import pandas as pd
        except ImportError:
            raise ImportError("pandas required for CSV import. Install with: pip install pandas")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        df = pd.read_csv(file_path)
        
        if column_name not in df.columns:
            raise ValueError(f"Column '{column_name}' not found in CSV. Available: {list(df.columns)}")
        
        # Combine all rows in column into single entry
        content = "\n\n".join(df[column_name].astype(str).tolist())
        
        return self.db.add_entry(
            content=content,
            source=file_path,
            source_type="csv",
            tags=tags
        )
    
    def import_csv_rows_separate(self, file_path: str, column_name: str, tags: str = None) -> list:
        """Import CSV rows as separate entries"""
        try:
            import pandas as pd
        except ImportError:
            raise ImportError("pandas required for CSV import. Install with: pip install pandas")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        df = pd.read_csv(file_path)
        
        if column_name not in df.columns:
            raise ValueError(f"Column '{column_name}' not found in CSV. Available: {list(df.columns)}")
        
        entry_ids = []
        for idx, row in df.iterrows():
            entry_id = self.db.add_entry(
                content=str(row[column_name]),
                source=f"{file_path} (row {idx})",
                source_type="csv",
                tags=tags
            )
            entry_ids.append(entry_id)
        
        return entry_ids
    
    def import_from_url(self, url: str, tags: str = None) -> int:
        """Import content from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            content = response.text
        except requests.RequestException as e:
            raise ValueError(f"Failed to fetch URL: {e}")
        
        return self.db.add_entry(
            content=content,
            source=url,
            source_type="url",
            tags=tags
        )
    
    def import_directory(self, dir_path: str, pattern: str = "*.md", tags: str = None) -> list:
        """Import all files matching pattern in directory"""
        if not os.path.isdir(dir_path):
            raise ValueError(f"Directory not found: {dir_path}")
        
        import glob
        
        files = glob.glob(os.path.join(dir_path, pattern))
        entry_ids = []
        
        for file_path in files:
            try:
                if file_path.endswith('.md'):
                    entry_id = self.import_markdown_file(file_path, tags)
                else:
                    entry_id = self.import_text_file(file_path, tags)
                entry_ids.append(entry_id)
                print(f"✓ Imported: {file_path}")
            except Exception as e:
                print(f"✗ Failed to import {file_path}: {e}")
        
        return entry_ids
