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

-- Bài tập 10: Lưu kết quả Bài tập 4 lên HDFS và xem EXPLAIN
g_car = GROUP dataset BY UniqueCarrier;
car_cnt = FOREACH g_car GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;
car_ord = ORDER car_cnt BY NFlights DESC;
top10_car = LIMIT car_ord 10;
EXPLAIN top10_car;
rmf /user/hadoopuser/bt10_top10_carrier;
STORE top10_car INTO '/user/hadoopuser/bt10_top10_carrier' USING PigStorage(',');
