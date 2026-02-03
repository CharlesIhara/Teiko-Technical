# Part 2 - Initial Analysis - Data Overview
# For each row (sample), computes the frequency of each cell type (e.g. b_cell, cd8_t_cell, etc)

import sqlite3

con = sqlite3.connect('cell_count.db')
cur = con.cursor()


# NOTE: need to multiply by 100.0 first for percentage calculation to avoid downcasting to integer
cur.execute("""
    WITH part2_table AS (
        SELECT 
            sample_id, 
            b_cell, 
            cd8_t_cell, 
            cd4_t_cell, 
            nk_cell, 
            monocyte, 
            (b_cell + cd8_t_cell + cd4_t_cell + nk_cell + monocyte) AS total_count
        FROM samples
    ) 
    SELECT 
        sample_id AS sample, 
        'b_cell' AS population, 
        b_cell AS count,
        total_count, 
        (100.0 * b_cell / total_count) AS percentage
    FROM part2_table

    UNION ALL

    SELECT
        sample_id AS sample, 
        'cd8_t_cell' AS population,
        cd8_t_cell AS count,
        total_count,
        (100.0 * cd8_t_cell / total_count) AS percentage
    FROM part2_table

    UNION ALL

    SELECT
        sample_id AS sample,
        'cd4_t_cell' AS population,
        cd4_t_cell AS count,
        total_count,
        (100.0 * cd4_t_cell / total_count) AS percentage
    FROM part2_table

    UNION ALL

    SELECT
        sample_id AS sample,
        'nk_cell' AS population,
        nk_cell AS count,
        total_count,
        (100.0 * nk_cell / total_count) AS percentage
    FROM part2_table

    UNION ALL

    SELECT
        sample_id AS sample,
        'monocyte' AS population,
        monocyte AS count,
        total_count,
        (100.0 * monocyte / total_count) AS percentage
    FROM part2_table

    ORDER BY sample, population;
""")

# print the result
# last value of each row is the percentage of a given cell type in a given sample
result = cur.fetchall()
for row in result:
    print(row)

con.close()