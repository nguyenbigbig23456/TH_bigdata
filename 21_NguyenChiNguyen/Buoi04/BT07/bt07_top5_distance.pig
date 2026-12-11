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

-- Bài tập 7: Tổng quãng đường bay (Distance ép kiểu int) theo hãng, lấy Top 5
dist_ok = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (int)Distance AS Dist;
dist_clean = FILTER dist_ok BY Dist IS NOT NULL AND Dist > 0;
g_car = GROUP dist_clean BY Carrier;
car_dist = FOREACH g_car GENERATE group AS Carrier, SUM(dist_clean.Dist) AS TotalDistance;
car_ord = ORDER car_dist BY TotalDistance DESC;
top5_dist = LIMIT car_ord 5;
DUMP top5_dist;
