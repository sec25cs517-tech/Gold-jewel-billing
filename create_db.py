"""
create_db.py  -  moves your CSV files into a SQLite database (gold.db).

Run it from your project folder:   python create_db.py
Run it again any time you edit a CSV and want the database refreshed
(it REPLACES the tables each time).
"""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
DB = BASE / "gold.db"

# CSV file  ->  table name in the database
FILES = {
    "inventory.csv": "inventory",
    "jewellery_data.csv": "jewellery",
    "design_data.csv": "designs",
}

# Columns that must be numbers (the rest stay as text)
NUMBER_COLUMNS = ["weight_g", "making_pct", "wastage_pct", "stone_wt_ct",
                  "stone_amount", "stone_charge", "extra_making_pct"]

with closing(sqlite3.connect(DB)) as con:
    for csv_name, table in FILES.items():
        path = BASE / csv_name
        if not path.exists():
            print(f"SKIPPED  {csv_name} (file not found)")
            continue

        # read everything as text first, so sizes like 2.10 stay "2.10"
        data = pd.read_csv(path, dtype=str, keep_default_na=False)
        data.columns = [c.strip() for c in data.columns]
        for col in NUMBER_COLUMNS:
            if col in data.columns:
                data[col] = pd.to_numeric(
                    data[col], errors="coerce").fillna(0.0)

        data.to_sql(table, con, if_exists="replace", index=False)
        print(f"OK       {csv_name} -> table '{table}' ({len(data)} rows)")

    # each tag must be unique, so two items can never share one tag
    try:
        con.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_tag ON inventory(tag)")
    except sqlite3.IntegrityError:
        print("WARNING  some tags are repeated in inventory.csv. Fix them and run again.")

    con.commit()

print("\nDone. Database file:", DB)
