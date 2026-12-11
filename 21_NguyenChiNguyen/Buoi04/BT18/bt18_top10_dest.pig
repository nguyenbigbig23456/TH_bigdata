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

-- Bài tập 18: 10 sân bay đến (Dest) có nhiều chuyến hạ cánh nhất
g_dst = GROUP dataset BY Dest;
dst_cnt = FOREACH g_dst GENERATE group AS Dest, COUNT_STAR(dataset) AS NFlights;
dst_ord = ORDER dst_cnt BY NFlights DESC;
top10_dst = LIMIT dst_ord 10;
rmf /user/hadoopuser/bt18_top10_dest;
STORE top10_dst INTO '/user/hadoopuser/bt18_top10_dest' USING PigStorage(',');
DUMP top10_dst;
