# src/etl_load.py
from datetime import date, timedelta
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "duckdb:///data/warehouse.duckdb"
SID = "2026201231"
DOM = "onlayn_kurs"


def execute_ddl(engine):
    with open("schema.sql", "r", encoding="utf-8") as f:
        ddl_script = f.read()
    with engine.begin() as conn:
        for stmt in ddl_script.split(";"):
            if stmt.strip():
                conn.execute(text(stmt))


def load_dimensions_and_facts(engine):
    df_people = pd.read_csv(f"data/{DOM}_people_{SID}.csv")
    df_items = pd.read_csv(f"data/{DOM}_items_{SID}.csv")
    df_events = pd.read_csv(f"data/{DOM}_events_{SID}.csv")

    with engine.begin() as conn:
        # 1. dim_date (data aralığına uyğun: 2026-01-01 - 2026-12-31)
        start_dt = date(2026, 1, 1)
        end_dt = date(2026, 12, 31)
        cur = start_dt
        date_rows = []
        while cur <= end_dt:
            date_rows.append({
                "date_sk": int(cur.strftime("%Y%m%d")),
                "full_date": cur,
                "year": cur.year,
                "month": cur.month,
                "month_name": cur.strftime("%B"),
                "day": cur.day,
                "quarter": (cur.month - 1) // 3 + 1,
            })
            cur += timedelta(days=1)

        conn.execute(
            text("""
                INSERT INTO dim_date (date_sk, full_date, year, month, month_name, day, quarter)
                VALUES (:date_sk, :full_date, :year, :month, :month_name, :day, :quarter)
            """),
            date_rows,
        )

        # 2. dim_branch
        all_branches = sorted(set(df_people["branch"]).union(set(df_events["branch"])))
        branch_map = {b: idx + 1 for idx, b in enumerate(all_branches)}
        conn.execute(
            text("INSERT INTO dim_branch (branch_sk, branch_name) VALUES (:sk, :name)"),
            [{"sk": sk, "name": name} for name, sk in branch_map.items()],
        )

        # 3. dim_course
        course_rows = []
        price_map = {}
        for idx, row in df_items.iterrows():
            sk = idx + 1
            price_map[int(row["item_id"])] = float(row["price"])
            course_rows.append({
                "course_sk": sk,
                "item_id": int(row["item_id"]),
                "title": row["title"],
                "category": row["category"],
                "price": float(row["price"]),
            })
        conn.execute(
            text("""
                INSERT INTO dim_course (course_sk, item_id, title, category, price)
                VALUES (:course_sk, :item_id, :title, :category, :price)
            """),
            course_rows,
        )

        # 4. dim_student (ilkin versiya: valid_from = 2026-01-01)
        student_rows = []
        for idx, row in df_people.iterrows():
            student_rows.append({
                "person_sk": idx + 1,
                "person_id": int(row["person_id"]),
                "name": row["name"],
                "branch": row["branch"],
                "plan": row["plan"],
                "valid_from": date(2026, 1, 1),
                "valid_to": date(9999, 12, 31),
                "is_current": True,
            })
        conn.execute(
            text("""
                INSERT INTO dim_student (person_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
                VALUES (:person_sk, :person_id, :name, :branch, :plan, :valid_from, :valid_to, :is_current)
            """),
            student_rows,
        )

        # 5. fact_enrollments (ilkin yükləmə)
        fact_rows = []
        for idx, row in df_events.iterrows():
            item_id = int(row["item_id"])
            qty = int(row["quantity"])
            u_price = price_map[item_id]
            dt_sk = int(str(row["event_date"]).replace("-", ""))
            fact_rows.append({
                "enrollment_sk": idx + 1,
                "event_id": int(row["event_id"]),
                "person_sk": int(row["person_id"]),
                "course_sk": item_id,
                "branch_sk": branch_map[row["branch"]],
                "date_sk": dt_sk,
                "quantity": qty,
                "unit_price": u_price,
                "total_amount": round(qty * u_price, 2),
            })
        conn.execute(
            text("""
                INSERT INTO fact_enrollments
                (enrollment_sk, event_id, person_sk, course_sk, branch_sk, date_sk, quantity, unit_price, total_amount)
                VALUES (:enrollment_sk, :event_id, :person_sk, :course_sk, :branch_sk, :date_sk, :quantity, :unit_price, :total_amount)
            """),
            fact_rows,
        )


def print_row_counts(engine):
    tables = ["dim_date", "dim_branch", "dim_course", "dim_student", "fact_enrollments"]
    with engine.connect() as conn:
        print("=== Cədvəl sətir sayları (ilkin yükləmə) ===")
        for t in tables:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
            print(f"{t:<20}: {cnt}")


if __name__ == "__main__":
    engine = create_engine(DB_URL)
    execute_ddl(engine)
    load_dimensions_and_facts(engine)
    print_row_counts(engine)
