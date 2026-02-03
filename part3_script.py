# Part 3 - Create boxplot of cell population frequencies and run statistical analysis comparing responders
# and non-responders in PBMC samples from melanoma patients treated with miraclib

import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import mannwhitneyu

con = sqlite3.connect('cell_count.db')
cur = con.cursor()

# NOTE: need to multiply by 100.0 first for percentage calculation to avoid downcasting to integer
query = """
    WITH part3_table AS (
        SELECT 
            samples.sample_id, 
            samples.subject_id,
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
        WHERE subjects.condition = 'melanoma'
        AND subjects.treatment = 'miraclib'
        AND samples.sample_type = 'PBMC'
    )
    SELECT 
        sample_id AS sample, 
        response,
        'b_cell' AS population, 
        b_cell AS count,
        total_count, 
        (100.0 * b_cell / total_count) AS percentage
    FROM part3_table

    UNION ALL

    SELECT
        sample_id AS sample, 
        response,
        'cd8_t_cell' AS population,
        cd8_t_cell AS count,
        total_count,
        (100.0 * cd8_t_cell / total_count) AS percentage
    FROM part3_table

    UNION ALL

    SELECT
        sample_id AS sample,
        response,
        'cd4_t_cell' AS population,
        cd4_t_cell AS count,
        total_count,
        (100.0 * cd4_t_cell / total_count) AS percentage
    FROM part3_table

    UNION ALL

    SELECT
        sample_id AS sample,
        response,
        'nk_cell' AS population,
        nk_cell AS count,
        total_count,
        (100.0 * nk_cell / total_count) AS percentage
    FROM part3_table

    UNION ALL

    SELECT
        sample_id AS sample,
        response,
        'monocyte' AS population,
        monocyte AS count,
        total_count,
        (100.0 * monocyte / total_count) AS percentage
    FROM part3_table

    ORDER BY sample, population;     
"""

def test_query(query):
    cur.execute(query)
    result = cur.fetchall()
    for row in result:
        print(row)

def execute_query(query):
     # execute query
    df = pd.read_sql_query(query, con)
    con.close()
    return df

def create_boxplot(df):
    data = [
        df[(df['response'] == 'yes') & (df['population'] == 'b_cell')]['percentage'],
        df[(df['response'] == 'no') & (df['population'] == 'b_cell')]['percentage'],
        df[(df['response'] == 'yes') & (df['population'] == 'cd8_t_cell')]['percentage'],
        df[(df['response'] == 'no') & (df['population'] == 'cd8_t_cell')]['percentage'],
        df[(df['response'] == 'yes') & (df['population'] == 'cd4_t_cell')]['percentage'],
        df[(df['response'] == 'no') & (df['population'] == 'cd4_t_cell')]['percentage'],
        df[(df['response'] == 'yes') & (df['population'] == 'nk_cell')]['percentage'],
        df[(df['response'] == 'no') & (df['population'] == 'nk_cell')]['percentage'],
        df[(df['response'] == 'yes') & (df['population'] == 'monocyte')]['percentage'],
        df[(df['response'] == 'no') & (df['population'] == 'monocyte')]['percentage']
    ]
    labels = [
        'b_cell, responder',
        'b_cell, non-responder',
        'cd8_t_cell, responder',
        'cd8_t_cell, non-responder',
        'cd4_t_cell, responder',
        'cd4_t_cell, non-responder',
        'nk_cell, responder',
        'nk_cell, non-responder',
        'monocyte, responder',
        'monocyte, non-responder'
    ]

    plt.figure()
    plt.boxplot(data, label=labels)
    plt.title("Relative frequencies of cell populations in Melanoma patients, stratified by response to Miraclib")
    plt.ylabel("Percentage of total cells (%)")
    plt.xticks(
        ticks=[0,1,2,3,4,5,6,7,8,9],
        labels=labels,
    )
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


# We will use a Mann-Whitney U test for statistical testing
# this is safer than a t-test because it doesn't assume normally distributed cell populations
def stat_test(df, threshold=0.05):
    # store results
    results = {
        'population':[],
        'mwu_statistic':[],
        'p-value':[]
    }

    # For each cell population, test whether responders are significantly different from non-responders
    for pop in df['population'].unique():
        subset = df[df['population'] == pop]
        responders = subset[subset['response'] == 'yes']['percentage']
        non_responders = subset[subset['response'] == 'no']['percentage']

        # NOTE: we use the default alternative hypothesis of 'two-sided' 
        # to account for responders being less than non-responders or vice-versa
        mwu_statistic, p_value = mannwhitneyu(responders, non_responders, alternative='two-sided')
        results['population'].append(pop)
        results['mwu_statistic'].append(mwu_statistic)
        results['p-value'].append(p_value)

    # get the significant results (p-value < threshold)
    results = pd.DataFrame(results)
    
    # save the results to a csv (for dashboard)
    results.to_csv("part3_stats.csv", index=False)

    significant_results = results[results['p-value'] < threshold]
    print("List of cell populations with significantly different frequencies in responders and non-responder subjects:")
    print(significant_results)


# CALL FUNCTIONS:
# 1. execute the query
df = execute_query(query)
print("Number of rows in part3 df: ", len(df))

# 2. export the df to csv (for dashboard)
df.to_csv("part3_analysis.csv", index=False)

# 3. run stat test
stat_test(df)

# 4. plot
create_boxplot(df)

con.close()