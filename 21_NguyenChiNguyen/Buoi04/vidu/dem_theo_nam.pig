-- Mục 6.1: Kịch bản có tham số YEAR
-- Chạy: pig -x mapreduce -param YEAR=1990 dem_theo_nam.pig
data = LOAD '/dataexpo/$YEAR.csv' USING PigStorage(',');
rows = FILTER data BY $0 != 'Year';
g = GROUP rows ALL;
n = FOREACH g GENERATE '$YEAR' AS year, COUNT_STAR(rows) AS n_flights;
DUMP n;
