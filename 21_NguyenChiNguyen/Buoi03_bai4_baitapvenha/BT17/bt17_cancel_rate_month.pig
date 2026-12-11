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

-- Bài tập 17: Tỷ lệ hủy chuyến theo 12 tháng
g_mo = GROUP dataset BY (int)Month;
mo_canc = FOREACH g_mo {
    c = FILTER dataset BY Cancelled == '1';
    GENERATE group AS Month,
             COUNT_STAR(dataset) AS TotalFlights,
             COUNT_STAR(c) AS CancelledFlights,
             ROUND_TO(100.0 * COUNT_STAR(c) / COUNT_STAR(dataset), 2) AS CancelRatePct;
};
mo_ord = ORDER mo_canc BY Month ASC;
rmf /user/hadoopuser/bt17_cancel_rate_month;
STORE mo_ord INTO '/user/hadoopuser/bt17_cancel_rate_month' USING PigStorage(',');
DUMP mo_ord;
