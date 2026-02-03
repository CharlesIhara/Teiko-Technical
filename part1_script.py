# Part 1 - loading script to initialize database and insert data from csv file 

import sqlite3
import csv

# create a connection to database file on-disk (creates it if it doesn't already exist)
con = sqlite3.connect("cell_count.db")

# create a database cursor
cur = con.cursor()

# initialize the database schema
cur.executescript("""
    PRAGMA foreign_keys = ON;    
    
    -- separate project table for future projects
    CREATE TABLE IF NOT EXISTS projects (
        project_id TEXT PRIMARY KEY
    );

    CREATE TABLE IF NOT EXISTS subjects (
        subject_id TEXT PRIMARY KEY,
        project_id TEXT,
        condition TEXT,
        age INTEGER,
        sex TEXT,
        treatment TEXT,
        response TEXT,
        FOREIGN KEY (project_id) REFERENCES projects(project_id)
    );    

    CREATE TABLE IF NOT EXISTS samples (
        sample_id TEXT PRIMARY KEY,
        subject_id TEXT,
        sample_type TEXT,
        time_from_treatment_start INTEGER,
        b_cell INTEGER,
        cd8_t_cell INTEGER,
        cd4_t_cell INTEGER,
        nk_cell INTEGER,
        monocyte INTEGER,
        FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
    );
""")

# read each line of the csv, and insert into database
with open('cell-count.csv') as f:

    # create a csv DictReader to access columns by name (rather than index)
    reader = csv.DictReader(f)

    # each row is a dictionary with keys = column names
    for row in reader:

        # insert project (if new), otherwise ignore
        cur.execute("""
            INSERT OR IGNORE INTO projects(project_id)
            VALUES (?)
        """, (row['project'],))

        # insert subject (if new), otherwise ignore
        cur.execute("""
            INSERT OR IGNORE INTO subjects(subject_id, project_id, condition, age, sex, treatment, response)
            VALUES (?,?,?,?,?,?,?)
        """, (row['subject'], 
              row['project'], 
              row.get('condition'),
              row.get('age'),
              row.get('sex'),
              row.get('treatment'),
              row.get('response')
            )
        )

        # insert sample (if new), otherwise replace existing one
        cur.execute("""
            INSERT OR REPLACE INTO samples (sample_id, subject_id, sample_type, time_from_treatment_start, b_cell, cd8_t_cell, cd4_t_cell, nk_cell, monocyte)            
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (row['sample'], 
              row['subject'], 
              row.get('sample_type'),
              row.get('time_from_treatment_start'),
              row.get('b_cell'),
              row.get('cd8_t_cell'),
              row.get('cd4_t_cell'),
              row.get('nk_cell'),
              row.get('monocyte')
            )
        )

# commit all INSERTs once at the end (for faster performance)
con.commit()


# testing
print("TEST 1: number of rows (should return 10500)")
print(cur.execute("SELECT COUNT(*) FROM samples").fetchall())

print("TEST 2: number of subjects (should return 10500 samples / 3 samples per subject = 3500 subjects)")
print(cur.execute("SELECT COUNT(DISTINCT subject_id) FROM subjects").fetchall())

print("TEST 3: number of projects (should return 3)")
print(cur.execute("SELECT COUNT(*) FROM projects").fetchall())


# close the db connection
con.close()



