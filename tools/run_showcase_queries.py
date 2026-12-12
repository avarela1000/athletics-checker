"""
Runs every query in docs/showcase_queries.sql and prints the results.

    python tools/run_showcase_queries.py
"""

import re
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
sql = (PROJECT_DIR / "docs" / "showcase_queries.sql").read_text()

conn = sqlite3.connect(PROJECT_DIR / "project.db")

for chunk in re.split(r"\n-- (?=Q\d+\.)", sql)[1:]:
    title = chunk.splitlines()[0]
    query = "\n".join(l for l in chunk.splitlines()[1:]
                      if not l.strip().startswith("--"))
    print("=" * 70)
    print(title)
    print(pd.read_sql_query(query, conn).to_string(index=False))
    print()
