%default INPUT '/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv'

%default CARRIERS '/dataexpo/carriers.csv'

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

-- Bài tập 13: Ghép Top 5 hãng trễ thấp nhất với danh mục carriers.csv bằng JOIN
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier,
    ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr,
    COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;

carriers_raw = LOAD '$CARRIERS' USING PigStorage(',') AS (Code:chararray, Description:chararray);
carriers = FILTER carriers_raw BY Code != 'Code';

joined = JOIN car_best5 BY Carrier, carriers BY Code;
res = FOREACH joined GENERATE car_best5::Carrier AS Code,
    carriers::Description AS CarrierName,
    car_best5::AvgArr AS AvgArrDelay,
    car_best5::NFlights AS NFlights;
res_ord = ORDER res BY AvgArrDelay ASC;
DUMP res_ord;
