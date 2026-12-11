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

-- Bài tập 2: Số chuyến bay theo năm (1987-1996)
g_yr = GROUP dataset BY (int)Year;
yr_cnt = FOREACH g_yr GENERATE group AS Year, COUNT_STAR(dataset) AS NFlights;
yr_sorted = ORDER yr_cnt BY Year ASC;
rmf /user/hadoopuser/q_year_count;
STORE yr_sorted INTO '/user/hadoopuser/q_year_count' USING PigStorage(',');
DUMP yr_sorted;
