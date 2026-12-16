# Həftə 3 Hesabatı — Ulduz Sxemi və Analitik SQL

- **Tələbə:** Ugur Muxtarov (ID: `M2026201231`)
- **Qrup:** M656a
- **Domen:** `onlayn_kurs` (tələbə, kurs, qeydiyyat)
- **Filiallar:** `Nəsimi`, `Nərimanov`, `Yasamal`

## 1. Domen Təhlili və Fakt Dənəvərliyi
`onlayn_kurs` domeni üzrə biznes prosesində tələbələr (`dim_student`) müxtəlif filiallar (`Nəsimi`, `Nərimanov`, `Yasamal`) vasitəsilə A, B, C və D kateqoriyalı onlayn kurslara (`dim_course`) qeydiyyatdan keçirlər. Hər qeydiyyat əməliyyatında kursun vahid qiyməti və alınan miqdar (`quantity`) əsasında ümumi ödəniş məbləği (`total_amount`) formalaşır. Zaman keçdikcə tələbələrin abunəlik planları (`standart` / `premium`) və bağlı olduqları filiallar dəyişə bilir.

**Fakt cədvəlinin dənəvərliyi:** `fact_enrollments` cədvəlindəki hər bir sətir bir tələbənin konkret bir tarixdə, konkret bir filial üzərindən etdiyi **tək bir kurs qeydiyyatı əməliyyatını** (`event_id`) ifadə edir.

## 2. Yüklənmiş Cədvəllərin Sətir Sayları

| Cədvəl | Növ | Sətir sayı | İzah |
| :--- | :--- | :---: | :--- |
| `dim_date` | Ölçü (Dimension) | 365 | 2026-01-01 – 2026-12-31 tam təqvim ili |
| `dim_branch` | Ölçü (Dimension) | 3 | `Nərimanov`, `Nəsimi`, `Yasamal` |
| `dim_course` | Ölçü (Dimension) | 300 | Unikal onlayn kurs kataloqu |
| `dim_student` | Ölçü (SCD Type 2) | 832 | 800 ilkin tələbə + 32 tarixi versiya dəyişikliyi |
| `fact_enrollments` | Fakt (Fact) | 25,000 | Bütün kurs qeydiyyatı tranzaksiyaları |

## 3. SCD Type 2 Tətbiqi və Ən Çox Dəyişiklik Olan Tələbə
`onlayn_kurs_changes_2026201231.csv` faylındakı 61 qeyd xronoloji ardıcıllıqla emal edildi; real atribut dəyişikliyi yaradan hallar üzrə `dim_student` cədvəlinə 32 yeni versiya əlavə olundu (cəmi 832 sətir). Məsələn, `person_id = 16` (`tələbə_16`) üçün tarixçə belədir:
- `person_sk = 16`: `Nərimanov`, `standart` (`2026-01-01` → `2026-05-31`, `is_current = FALSE`)
- `person_sk = 801`: `Nərimanov`, `premium` (`2026-06-01` → `9999-12-31`, `is_current = TRUE`)

## 4. Analitik SQL Sorğularının Nəticələri

### (a) Filial üzrə aylıq hadisə sayı və gəlir (CTE — ilk sətirlər)
| Filial | İl | Ay | Qeydiyyat sayı | Ümumi gəlir |
| :--- | :---: | :---: | :---: | :---: |
| Nərimanov | 2026 | 1 | 732 | 35,211.09 |
| Nəsimi | 2026 | 1 | 783 | 40,103.72 |
| Yasamal | 2026 | 1 | 785 | 37,052.17 |
| Nərimanov | 2026 | 2 | 741 | 37,553.26 |

### (b) Hər ayın Top-3 kursu (`DENSE_RANK` seçimi və ilk sətirlər)
Eyni gəlirə malik kurslar olduqda sıra nömrəsində boşluq yaranmaması və 3-cü yerin kəsilməməsi üçün `RANK()` əvəzinə **`DENSE_RANK()`** seçilmişdir:
- **1-ci ay:** `#1` `kurs_87` (Kateqoriya A, 42 ədəd, **1,401.12**), `#2` `kurs_58` (B, 36 ədəd, **1,332.00**), `#3` `kurs_24` (A, 36 ədəd, **1,316.88**)
- **2-ci ay:** `#1` `kurs_259` (Kateqoriya D, 40 ədəd, **1,592.40**), `#2` `kurs_212` (D, 35 ədəd, **1,382.85**), `#3` `kurs_282` (C, 32 ədəd, **1,229.12**)

### (c) Filial üzrə aylıq gəlir artım faizi (`LAG` — `Nərimanov` nümunəsi)
- **Ay 1:** 35,211.09 (`NULL` — əvvəlki ay yoxdur)
- **Ay 2:** 37,553.26 (**+6.65%**)
- **Ay 3:** 37,074.13 (**-1.28%**)
- **Ay 4:** 39,119.03 (**+5.52%**)

### (d) Heç vaxt istifadə olunmamış kurslar (`LEFT JOIN ... IS NULL`)
Nəticə: **0 sətir**. 25,000 qeydiyyat əməliyyatı 300 kurs arasında təsadüfi paylandığı üçün bütün kurslara ən azı bir dəfə qeydiyyat olmuşdur.

### (e) Tələbənin tarixi filialı (SCD 2) vs cari filialı (SCD 1) üzrə gəlir müqayisəsi

| Tələbə filialı | SCD 2 Gəlir (Tarixi) | SCD 1 Gəlir (Cari) | Fərq (`SCD1 - SCD2`) |
| :--- | :---: | :---: | :---: |
| Nərimanov | 392,856.60 | 392,521.92 | -334.68 |
| Nəsimi | 432,900.64 | 439,094.28 | +6,193.64 |
| Yasamal | 438,337.52 | 432,478.56 | -5,858.96 |

**İzah:** Tələbələr il ərzində filial dəyişdikdə SCD 1 köhnə qeydiyyatların hamısını tələbənin yeni (cari) filialına yazır (`Nəsimi` +6,193.64 artıq, `Yasamal` -5,858.96 əskik görünür). Keçmiş dövr üzrə maliyyə auditi və filial KPI-ları üçün **SCD 2** düzgündür; cari aktiv müştəri bazasının ümumi dəyərini görmək üçün isə **SCD 1** istifadə olunur.

### (f) `EXPLAIN ANALYZE` Nəticəsi
25,000 sətirlik kiçik həcmdə DuckDB vektorlaşdırılmış sütun skanı və hash-join alqoritmi ilə sorğunu indeksdən əvvəl **0.0055 saniyəyə**, indeks yaradıldıqdan sonra isə **0.0068 saniyəyə** icra etdi (sütun yönümlü mühərrikdə kiçik cədvəllər üçün tam skan artıq L1/L2 keşdə baş verdiyindən B-Tree indeks əlavə yoxlama xərci yaradır).

## 5. SQL Injection Testi və Alətlərdən Öyrəndiklərim
- **SQL Injection:** `' OR '1'='1` girişi sətir birləşdirmə (`f"..."`) ilə yazılmış funksiyada `WHERE branch_name = '' OR '1'='1'` şərtinə çevrilərək bazadakı bütün 3 filialı (`Nərimanov`, `Nəsimi`, `Yasamal`) sızdırdı. SQLAlchemy bind parametrləri (`:branch_name`) tətbiq edildikdən sonra giriş adi mətn kimi qəbul edildi və **0 sətir** qaytarılaraq hücum tam bloklandı.
- **Alətlər:** `EXPLAIN ANALYZE` və SQLAlchemy parametrli sorğularının (`text(...), params`) həm təhlükəsizlik, həm də sorğu planını görmək baxımından kritik olduğunu praktiki olaraq təsdiqlədim.
