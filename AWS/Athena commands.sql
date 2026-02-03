-- Run these SQL commands in AWS Athena Console to upload the data for the dashboard in AWS QuickSight


-- create the database
CREATE DATABASE cell_count;

-- create the table of all_data from csv
-- source: https://docs.aws.amazon.com/athena/latest/ug/lazy-simple-serde.html
CREATE EXTERNAL TABLE cell_count.all_data (
    project STRING,
    subject STRING,
    condition STRING,
    age INT,
    sex STRING,
    treatment STRING,
    response STRING,
    sample STRING,
    sample_type STRING,
    time_from_treatment_start INT,
    b_cell INT,
    cd8_t_cell INT,
    cd4_t_cell INT,
    nk_cell INT,
    monocyte INT
)
    ROW FORMAT DELIMITED
        FIELDS TERMINATED BY ','
        ESCAPED BY '\\'
        LINES TERMINATED BY '\n'
    LOCATION 's3://teiko-technical-data/csv_data'
TBLPROPERTIES ("skip.header.line.count"="1");

-- create the smaller table for part 3 (using direct csv upload)
CREATE EXTERNAL TABLE cell_count.part3_data (
    sample STRING,
    response STRING,
    population STRING,
    count INT,
    total_count INT,
    percentage DOUBLE
)
    ROW FORMAT DELIMITED
        FIELDS TERMINATED BY ','
        ESCAPED BY '\\'
        LINES TERMINATED BY '\n'
    LOCATION 's3://teiko-technical-data/part3_data/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- create another small table for part 3 statistics (using direct csv upload)
CREATE EXTERNAL TABLE cell_count.part3_stats (
    population STRING,
    mwu_statistic DOUBLE,
    p_value DOUBLE
)
    ROW FORMAT DELIMITED
        FIELDS TERMINATED BY ','
        ESCAPED BY '\\'
        LINES TERMINATED BY '\n'
    LOCATION 's3://teiko-technical-data/part3_stats_data/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- create smaller table for part 4 (using subset of all_data)
CREATE TABLE cell_count.part4_data
WITH (
    format = 'PARQUET'
)
AS
    SELECT *
    FROM cell_count.all_data
    WHERE condition = 'melanoma'
    AND treatment = 'miraclib'
    AND sample_type = 'PBMC'
    AND time_from_treatment_start = 0;