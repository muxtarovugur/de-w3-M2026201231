# src/apply_scd2.py
from datetime import date, datetime, timedelta
import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "duckdb:///data/warehouse.duckdb"
SID = "2026201231"
DOM = "onlayn_kurs"


def apply_scd_type_2(engine):
    df_changes = pd.read_csv(f"data/{DOM}_changes_{SID}.csv")
    # Xronoloji ardıcıllıqla emal edirik
    df_changes["changed_at_dt"] = pd.to_datetime(df_changes["changed_at"]).dt.date
    df_changes = df_changes.sort_values(["changed_at_dt", "person_id"]).reset_index(drop=True)

    with engine.begin() as conn:
        max_sk = conn.execute(text("SELECT MAX(person_sk) FROM dim_student")).scalar()
        next_sk = int(max_sk) + 1

        for _, ch in df_changes.iterrows():
            pid = int(ch["person_id"])
            new_branch = ch["new_branch"]
            new_plan = ch["new_plan"]
            ch_date = ch["changed_at_dt"]

            # Cari aktiv versiyanı tapırıq
            cur_row = conn.execute(
                text("""
                    SELECT person_sk, name, branch, plan, valid_from
                    FROM dim_student
                    WHERE person_id = :pid AND is_current = TRUE
                """),
                {"pid": pid},
            ).fetchone()

            if not cur_row:
                continue

            cur_sk, name, old_branch, old_plan, old_valid_from = cur_row

            # Əgər dəyərlər doğrudan dəyişibsə yeni versiya açırıq
            if old_branch == new_branch and old_plan == new_plan:
                continue

            # Eyni gündə ikinci dəyişiklik gələrsə mövcud cari sətri yeniləyirik
            if old_valid_from == ch_date:
                conn.execute(
                    text("""
                        UPDATE dim_student
                        SET branch = :branch, plan = :plan
                        WHERE person_sk = :sk
                    """),
                    {"branch": new_branch, "plan": new_plan, "sk": cur_sk},
                )
            else:
                # Köhnə versiyanı bağlayırıq
                conn.execute(
                    text("""
                        UPDATE dim_student
                        SET valid_to = :v_to, is_current = FALSE
                        WHERE person_sk = :sk
                    """),
                    {"v_to": ch_date - timedelta(days=1), "sk": cur_sk},
                )
                # Yeni versiyanı əlavə edirik
                conn.execute(
                    text("""
                        INSERT INTO dim_student (person_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
                        VALUES (:sk, :pid, :name, :branch, :plan, :v_from, :v_to, TRUE)
                    """),
                    {
                        "sk": next_sk,
                        "pid": pid,
                        "name": name,
                        "branch": new_branch,
                        "plan": new_plan,
                        "v_from": ch_date,
                        "v_to": date(9999, 12, 31),
                    },
                )
                next_sk += 1

        # Fakt cədvəlindəki person_sk-ləri hadisə tarixinə uyğun SCD2 versiyasına bağlayırıq
        conn.execute(
            text("""
                UPDATE fact_enrollments AS f
                SET person_sk = s.person_sk
                FROM dim_student AS s, dim_date AS d, dim_student AS old_s
                WHERE f.person_sk = old_s.person_sk
                  AND f.date_sk = d.date_sk
                  AND old_s.person_id = s.person_id
                  AND d.full_date BETWEEN s.valid_from AND s.valid_to
            """)
        )

        total_dim = conn.execute(text("SELECT COUNT(*) FROM dim_student")).scalar()
        print(f"SCD Type 2 tətbiq edildi. dim_student cəmi sətir sayı: {total_dim}\n")

        # Ən çox dəyişiklik olan şəxsin bütün versiyaları
        top_versions = conn.execute(
            text("""
                WITH top_person AS (
                    SELECT person_id
                    FROM dim_student
                    GROUP BY person_id
                    ORDER BY COUNT(*) DESC, person_id ASC
                    LIMIT 1
                )
                SELECT s.*
                FROM dim_student s
                JOIN top_person t ON s.person_id = t.person_id
                ORDER BY s.valid_from
            """)
        ).fetchall()

        print("=== Ən çox dəyişiklik olan tələbənin bütün SCD2 versiyaları ===")
        for r in top_versions:
            print(r)


if __name__ == "__main__":
    engine = create_engine(DB_URL)
    apply_scd_type_2(engine)
