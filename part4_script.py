# Part 4 - Run various queries
"""
query1: 
Identify all melanoma PBMC samples at baseline (time_from_treatment_start is 0) from patients who have been treated with miraclib. 

Among these samples, extend the query to determine:

query2a:
How many samples from each project

query2b:
How many subjects were responders/non-responders 

query2c:
How many subjects were males/females
"""

import sqlite3

con = sqlite3.connect('cell_count.db')
cur = con.cursor()

query1 = """
    SELECT 
        samples.sample_id, 
        subjects.subject_id, 
        subjects.project_id,
        subjects.age,
        subjects.sex,
        subjects.condition,
        subjects.treatment,
        subjects.response,
        samples.sample_type,
        samples.time_from_treatment_start,
        samples.b_cell,
        samples.cd8_t_cell,
        samples.cd4_t_cell,
        samples.nk_cell,
        samples.monocyte,
        (samples.b_cell + samples.cd8_t_cell + samples.cd4_t_cell + samples.nk_cell + samples.monocyte) AS total_count
    FROM samples
    JOIN subjects
    ON samples.subject_id = subjects.subject_id
    WHERE subjects.treatment = "miraclib"
    AND subjects.condition = "melanoma"
    AND samples.sample_type = "PBMC"
    AND time_from_treatment_start = 0;
    
"""

query2a = """
    WITH part4_table AS (
        SELECT 
            samples.sample_id, 
            subjects.subject_id, 
            subjects.project_id,
            subjects.age,
            subjects.sex,
            subjects.condition,
            subjects.treatment,
            subjects.response,
            samples.sample_type,
            samples.time_from_treatment_start,
            samples.b_cell,
            samples.cd8_t_cell,
            samples.cd4_t_cell,
            samples.nk_cell,
            samples.monocyte,
            (samples.b_cell + samples.cd8_t_cell + samples.cd4_t_cell + samples.nk_cell + samples.monocyte) AS total_count
        FROM samples
        JOIN subjects
        ON samples.subject_id = subjects.subject_id
        WHERE subjects.treatment = "miraclib"
        AND subjects.condition = "melanoma"
        AND samples.sample_type = "PBMC"
        AND time_from_treatment_start = 0
    )
    SELECT 
        project_id,
        COUNT(*) AS n_samples
    FROM part4_table
    GROUP BY project_id;
"""

query2b = """
    WITH part4_table AS (
        SELECT 
            samples.sample_id, 
            subjects.subject_id, 
            subjects.project_id,
            subjects.age,
            subjects.sex,
            subjects.condition,
            subjects.treatment,
            subjects.response,
            samples.sample_type,
            samples.time_from_treatment_start,
            samples.b_cell,
            samples.cd8_t_cell,
            samples.cd4_t_cell,
            samples.nk_cell,
            samples.monocyte,
            (samples.b_cell + samples.cd8_t_cell + samples.cd4_t_cell + samples.nk_cell + samples.monocyte) AS total_count
        FROM samples
        JOIN subjects
        ON samples.subject_id = subjects.subject_id
        WHERE subjects.treatment = "miraclib"
        AND subjects.condition = "melanoma"
        AND samples.sample_type = "PBMC"
    )
    SELECT 
        response,
        COUNT(DISTINCT subject_id) AS n_subjects
    FROM part4_table
    GROUP BY response;
"""

query2c = """
    WITH part4_table AS (
        SELECT 
            samples.sample_id, 
            subjects.subject_id, 
            subjects.project_id,
            subjects.age,
            subjects.sex,
            subjects.condition,
            subjects.treatment,
            subjects.response,
            samples.sample_type,
            samples.time_from_treatment_start,
            samples.b_cell,
            samples.cd8_t_cell,
            samples.cd4_t_cell,
            samples.nk_cell,
            samples.monocyte,
            (samples.b_cell + samples.cd8_t_cell + samples.cd4_t_cell + samples.nk_cell + samples.monocyte) AS total_count
        FROM samples
        JOIN subjects
        ON samples.subject_id = subjects.subject_id
        WHERE subjects.treatment = "miraclib"
        AND subjects.condition = "melanoma"
        AND samples.sample_type = "PBMC"
    )
    SELECT 
        sex,
        COUNT(DISTINCT subject_id) AS n_subjects
    FROM part4_table
    GROUP BY sex;
"""

# run each query, and print the results
queries = [query1, query2a, query2b, query2c]
messages = [
    "Query 1: Identify all melanoma PBMC samples at baseline (time_from_treatment_start is 0) from patients who have been treated with miraclib.",
    "Query 2a: How many samples from each project",
    "Query 2b: How many subjects were responders/non-responders",
    "Query 2c: How many subjects were males/females"
]
for i in range(len(queries)):
    cur.execute(queries[i])
    result = cur.fetchall()
    print(messages[i])
    for row in result:
        print(result)
    print()


