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

-- Bài tập 16: Tổng thời gian trễ đến (ArrDelay > 0) theo năm (1987-1996)
pos = FILTER dataset BY ArrDelay IS NOT NULL AND ArrDelay > 0;
g_yr = GROUP pos BY (int)Year;
yr_del = FOREACH g_yr GENERATE group AS Year, SUM(pos.ArrDelay) AS TotalArrDelayMin;
yr_ord = ORDER yr_del BY Year ASC;
rmf /user/hadoopuser/bt16_delay_year;
STORE yr_ord INTO '/user/hadoopuser/bt16_delay_year' USING PigStorage(',');
DUMP yr_ord;
