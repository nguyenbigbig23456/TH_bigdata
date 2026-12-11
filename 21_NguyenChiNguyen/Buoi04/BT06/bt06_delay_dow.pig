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

-- Bài tập 6: Độ trễ đến trung bình (ArrDelay) theo ngày trong tuần (DayOfWeek: 1=T2..7=CN)
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
g_dow = GROUP arr_ok BY (int)DayOfWeek;
dow_avg = FOREACH g_dow GENERATE group AS DayOfWeek,
    ROUND_TO(AVG(arr_ok.ArrDelay), 2) AS AvgArrDelay,
    COUNT_STAR(arr_ok) AS NFlights;
dow_sorted = ORDER dow_avg BY DayOfWeek ASC;
DUMP dow_sorted;
