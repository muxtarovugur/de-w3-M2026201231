-- schema.sql (DuckDB / PostgreSQL uyğun Ulduz Sxemi DDL)

DROP TABLE IF EXISTS fact_enrollments;
DROP TABLE IF EXISTS dim_student;
DROP TABLE IF EXISTS dim_course;
DROP TABLE IF EXISTS dim_branch;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_student (
    person_sk INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    branch VARCHAR(50) NOT NULL,
    plan VARCHAR(20) NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    is_current BOOLEAN NOT NULL
);

CREATE TABLE dim_course (
    course_sk INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title VARCHAR(100) NOT NULL,
    category VARCHAR(10) NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

CREATE TABLE dim_branch (
    branch_sk INTEGER PRIMARY KEY,
    branch_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE dim_date (
    date_sk INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name VARCHAR(20) NOT NULL,
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    quarter INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4)
);

CREATE TABLE fact_enrollments (
    enrollment_sk INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL UNIQUE,
    person_sk INTEGER NOT NULL REFERENCES dim_student(person_sk),
    course_sk INTEGER NOT NULL REFERENCES dim_course(course_sk),
    branch_sk INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    date_sk INTEGER NOT NULL REFERENCES dim_date(date_sk),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price >= 0),
    total_amount DECIMAL(12, 2) NOT NULL CHECK (total_amount >= 0)
);
