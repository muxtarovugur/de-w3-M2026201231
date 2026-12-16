# Qərar Jurnalı (DECISIONS.md) — Tələbə ID: M2026201231

## Qərar 1: Fakt cədvəlinin dənəvərliyi (Grain)
- **Seçim:** `fact_enrollments` cədvəlində ən aşağı tranzaksiya səviyyəsini — hər bir fərdi kurs qeydiyyatı hadisəsini (`event_id`, cəmi 25,000 sətir) saxlamaq.
- **Rədd edilən alternativ:** Datanı yükləmə zamanı aylıq və ya filial üzrə aqreqasiya edib saxlamaq.
- **Səbəb:** Əvvəlcədən aqreqasiya edilsəydi, tələbə səviyyəsində SCD Type 2 tarixçəsini (`person_sk`) hadisə tarixinə bağlamaq və kursların top-3 sıralamasını hesablamaq mümkün olmazdı.

## Qərar 2: Surroqat açarların (Surrogate Keys) tətbiqi
- **Seçim:** Bütün ölçü cədvəllərində təbii açarlardan (`person_id`, `item_id`) ayrı tam ədədli surroqat açarlar (`person_sk`, `course_sk`, `branch_sk`, `date_sk`) istifadə etmək.
- **Rədd edilən alternativ:** `person_id` və `item_id` kimi OLTP təbii açarlarını birbaşa `PRIMARY KEY` kimi saxlamaq.
- **Səbəb:** SCD Type 2 tətbiq edildikdə eyni tələbə (`person_id = 16`) `dim_student` cədvəlində birdən çox sətirdə (`person_sk = 16` və `801`) təkrarlanır. Təbii açar unikal ola bilməzdi; surroqat açar hər tarixi versiyanı unikal identifikasiya edir.

## Qərar 3: `dim_student` üçün SCD Type 2 seçimi
- **Seçim:** Tələbənin filial və plan dəyişikliklərini `valid_from`, `valid_to` və `is_current` sütunları ilə SCD Type 2 formatında saxlamaq.
- **Rədd edilən alternativ:** SCD Type 1 (köhnə sətrin üzərinə yazmaq).
- **Səbəb:** `onlayn_kurs_changes_2026201231.csv` faylında 61 dəyişiklik qeydi var. SCD Type 1 seçilsəydi, filialını dəyişən tələbələrin əvvəlki aylardakı gəlirləri yeni filialın adına yazılardı (`Nəsimi` üzrə +6,193.64 fərq yaranması kimi). SCD Type 2 tarixi dəqiqliyi qoruyur.
