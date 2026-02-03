# Answers the extra question: 
# Considering Melanoma males, what is the average number of B cells for responders at time=0? 
# Use two decimals (XXX.XX).

import sqlite3

con = sqlite3.connect('cell_count.db')
cur = con.cursor()

query = """
SELECT ROUND(AVG(b_cell), 2) AS b_cell_avg
FROM samples
JOIN subjects
ON samples.subject_id = subjects.subject_id
WHERE subjects.condition = 'melanoma'
AND subjects.treatment = 'miraclib'
AND samples.sample_type = 'PBMC'
AND subjects.response = 'yes'
AND subjects.sex = 'M'
AND samples.time_from_treatment_start = 0;
"""

print("Considering Melanoma males, what is the average number of B cells for responders at time=0?")
cur.execute(query)
for row in cur.fetchall():
    print(row)