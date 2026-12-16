# src/run_queries.py
import glob
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///data/warehouse.duckdb")

for sql_file in sorted(glob.glob("queries/*.sql")):
    print(f"\n{'='*60}\nFAYL: {sql_file}\n{'='*60}")
    with open(sql_file, "r", encoding="utf-8") as f:
        statements = [s.strip() for s in f.read().split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            res = conn.execute(text(stmt))
            if res.returns_rows:
                rows = res.fetchall()
                print(f"Sətir sayı: {len(rows)} | İlk 10 sətir:")
                for r in rows[:10]:
                    print("  ", r)
