
import sqlite3
import pandas as pd
import os

# --------------------------------
# 1. DATABASE PATH
# --------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FOLDER = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_FOLDER, "company.db")

os.makedirs(DB_FOLDER, exist_ok=True)


# --------------------------------
# 2. CONNECT TO DATABASE
# --------------------------------

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Enable foreign key constraints
cursor.execute("PRAGMA foreign_keys = ON")


# --------------------------------
# 3. CREATE EMPLOYEES TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    emp_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    department TEXT,
    salary REAL,
    city TEXT,
    experience INTEGER
)
""")


# --------------------------------
# 4. CREATE DEPARTMENTS TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    dept_id INTEGER PRIMARY KEY,
    department_name TEXT NOT NULL,
    manager TEXT
)
""")


# --------------------------------
# 5. CREATE PROJECTS TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY,
    project_name TEXT NOT NULL,
    dept_id INTEGER,
    budget REAL,
    FOREIGN KEY (dept_id)
    REFERENCES departments(dept_id)
)
""")


# --------------------------------
# 6. CREATE ATTENDANCE TABLE
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY,
    emp_id INTEGER,
    date TEXT,
    status TEXT,
    FOREIGN KEY (emp_id)
    REFERENCES employees(emp_id)
)
""")


# --------------------------------
# 7. CSV DATASET IMPORT
# --------------------------------

datasets = {
    "employees": "employees.csv",
    "departments": "departments.csv",
    "projects": "projects.csv",
    "attendance": "attendance.csv"
}

# Delete old sample records in dependency order
for table in ["attendance", "projects", "employees", "departments"]:
    cursor.execute(f"DELETE FROM {table}")

conn.commit()


# --------------------------------
# 8. IMPORT CSV INTO TABLES
# --------------------------------

import_order = [
    "departments",
    "employees",
    "projects",
    "attendance"
]

try:

    for table in import_order:

        file_name = datasets[table]

        file_path = os.path.join(DB_FOLDER, file_name)

        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        # Import records into existing table
        df.to_sql(
            table,
            conn,
            if_exists="append",
            index=False
        )

        print(
            f"{table} table: {len(df)} records imported"
        )

    conn.commit()

    print("\nCompany database created successfully!")

except Exception as e:

    conn.rollback()

    print("Error importing datasets:", e)

finally:

    conn.close()


# --------------------------------
# 9. DISPLAY DATABASE LOCATION
# --------------------------------

print("\nDatabase Location:")
print(DB_PATH)

print("\nTables Created:")
print("1. employees")
print("2. departments")
print("3. projects")
print("4. attendance")
