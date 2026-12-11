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

-- Bài tập 21: Sân bay xuất phát (Origin) có ArrDelay trung bình cao nhất của mỗi hãng
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
g_co = GROUP arr_ok BY (UniqueCarrier, Origin);
co_avg = FOREACH g_co GENERATE FLATTEN(group) AS (Carrier, Origin),
    ROUND_TO(AVG(arr_ok.ArrDelay), 2) AS AvgArrDelay,
    COUNT_STAR(arr_ok) AS NFlights;

g_car = GROUP co_avg BY Carrier;
worst = FOREACH g_car {
    sorted = ORDER co_avg BY AvgArrDelay DESC;
    top1 = LIMIT sorted 1;
    GENERATE FLATTEN(top1);
};
worst_ord = ORDER worst BY AvgArrDelay DESC;
DUMP worst_ord;
