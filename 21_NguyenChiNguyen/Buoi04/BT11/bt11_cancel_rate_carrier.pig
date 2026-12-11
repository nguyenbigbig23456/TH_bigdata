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

-- Bài tập 11: Tỷ lệ hủy chuyến theo hãng (chỉ xét hãng >= 10.000 chuyến)
g_car = GROUP dataset BY UniqueCarrier;
stats = FOREACH g_car {
    canc = FILTER dataset BY Cancelled == '1';
    GENERATE group AS Carrier,
             COUNT_STAR(dataset) AS TotalFlights,
             COUNT_STAR(canc) AS CancelledFlights,
             ROUND_TO(100.0 * COUNT_STAR(canc) / COUNT_STAR(dataset), 2) AS CancelRatePct;
};
big_car = FILTER stats BY TotalFlights >= 10000;
ord = ORDER big_car BY CancelRatePct DESC;
DUMP ord;
