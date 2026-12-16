# src/sql_injection_demo.py
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///data/warehouse.duckdb")


def search_branch_vulnerable(branch_input: str):
    """TƏHLÜKƏLİ: Sətir birləşdirmə (string concatenation) ilə sorğu."""
    raw_sql = f"SELECT branch_sk, branch_name FROM dim_branch WHERE branch_name = '{branch_input}'"
    print(f"[Zəif SQL]: {raw_sql}")
    with engine.connect() as conn:
        return conn.execute(text(raw_sql)).fetchall()


def search_branch_safe(branch_input: str):
    """TƏHLÜKƏSİZ: Parametrli (bind parameter) sorğu."""
    stmt = text("SELECT branch_sk, branch_name FROM dim_branch WHERE branch_name = :branch_name")
    print(f"[Təhlükəsiz SQL]: {stmt} | param={branch_input!r}")
    with engine.connect() as conn:
        return conn.execute(stmt, {"branch_name": branch_input}).fetchall()


if __name__ == "__main__":
    payload = "' OR '1'='1"

    print("--- 1. Zəif funksiya ilə SQL Injection sınağı ---")
    vuln_res = search_branch_vulnerable(payload)
    print(f"Nəticə ({len(vuln_res)} sətir qaytarıldı - BÜTÜN filiallar sızdı!): {vuln_res}\n")

    print("--- 2. Parametrli funksiya ilə eyni girişin sınağı ---")
    safe_res = search_branch_safe(payload)
    print(f"Nəticə ({len(safe_res)} sətir qaytarıldı - Injection bloklandı!): {safe_res}")
