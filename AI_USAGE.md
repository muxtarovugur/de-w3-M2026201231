# Süni İntellekt İstifadəsi (AI_USAGE.md)

Bu tapşırığın icrasında süni intellekt alətindən (Gemini) aşağıdakı məqsədlərlə köməkçi kimi istifadə edilmişdir:
1. Ulduz sxemi DDL strukturunun və SQLAlchemy parametrli yükləmə skriptlərinin nümunə şablonlarının qurulması.
2. Analitik SQL sorğularında (`DENSE_RANK`, `LAG`, SCD1/SCD2 müqayisəsi) sintaksisin yoxlanılması və `REPORT.md` / `DECISIONS.md` strukturunun tərtibi.

Bütün skriptlər və SQL sorğuları lokal mühitdə `M2026201231` ID-si ilə yaradılmış `onlayn_kurs` domeni (25,000 fakt, 832 SCD2 tələbə, 300 kurs) üzərində icra edilmiş, nəticələr təhlil olunmuş və məntiqi tam mənimsənilmişdir.
