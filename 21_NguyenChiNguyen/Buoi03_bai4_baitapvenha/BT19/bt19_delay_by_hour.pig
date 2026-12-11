%default INPUT '/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv'

dataset_raw = LOAD '$INPUT' USING PigStorage(',') AS (
    Year:chararray, Month:chararray, DayofMonth:chararray, DayOfWeek:chararray,
    DepTime:chararray, CRSDepTime:chararray, ArrTime:chararray, CRSArrTime:chararray,
    UniqueCarrier:chararray, FlightNum:chararray, TailNum:chararray,
    ActualElapsedTime:chararray, CRSElapsedTime:chararray, AirTime:chararray,
    ArrDelay:int, DepDelay:int, Origin:chararray, Dest:chararray, Distance:chararray,
    TaxiIn:chararray, TaxiOut:chararray, Cancelled:chararray, CancellationCode:chararray,
    Diverted:chararray, CarrierDelay:chararray, WeatherDelay:int, NASDelay:chararray,
    SecurityDelay:chararray, LateAircraftDelay:chararray
);
dataset = FILTER dataset_raw BY Year != 'Year';
valid = FILTER dataset BY (ArrDelay IS NOT NULL) AND (DepDelay IS NOT NULL);

-- Bài tập 19: Độ trễ khởi hành trung bình (DepDelay) theo giờ dự kiến (0-23)
dep_ok = FILTER dataset BY DepDelay IS NOT NULL AND CRSDepTime IS NOT NULL AND CRSDepTime != 'NA';
with_hr = FOREACH dep_ok GENERATE ((int)CRSDepTime / 100) AS Hour, DepDelay;
valid_hr = FILTER with_hr BY Hour >= 0 AND Hour <= 23;
g_hr = GROUP valid_hr BY Hour;
hr_avg = FOREACH g_hr GENERATE group AS Hour,
    ROUND_TO(AVG(valid_hr.DepDelay), 2) AS AvgDepDelay,
    COUNT_STAR(valid_hr) AS NFlights;
hr_ord = ORDER hr_avg BY Hour ASC;
rmf /user/hadoopuser/bt19_delay_by_hour;
STORE hr_ord INTO '/user/hadoopuser/bt19_delay_by_hour' USING PigStorage(',');
DUMP hr_ord;
