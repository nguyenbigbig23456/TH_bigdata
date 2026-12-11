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

-- Bài tập 14: Phân loại mức độ trễ (DungGio / TreNhe / TreNang) theo từng hãng
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
leveled = FOREACH arr_ok GENERATE UniqueCarrier AS Carrier,
    (ArrDelay <= 0 ? 'DungGio' : (ArrDelay <= 15 ? 'TreNhe' : 'TreNang')) AS Level;

g_car = GROUP leveled BY Carrier;
res = FOREACH g_car {
    dg = FILTER leveled BY Level == 'DungGio';
    tn = FILTER leveled BY Level == 'TreNhe';
    tng = FILTER leveled BY Level == 'TreNang';
    GENERATE group AS Carrier,
             COUNT_STAR(leveled) AS Total,
             COUNT_STAR(dg) AS NDungGio,
             ROUND_TO(100.0 * COUNT_STAR(dg) / COUNT_STAR(leveled), 2) AS PctDungGio,
             COUNT_STAR(tn) AS NTreNhe,
             ROUND_TO(100.0 * COUNT_STAR(tn) / COUNT_STAR(leveled), 2) AS PctTreNhe,
             COUNT_STAR(tng) AS NTreNang,
             ROUND_TO(100.0 * COUNT_STAR(tng) / COUNT_STAR(leveled), 2) AS PctTreNang;
};
res_ord = ORDER res BY Carrier ASC;
rmf /user/hadoopuser/bt14_delay_levels;
STORE res_ord INTO '/user/hadoopuser/bt14_delay_levels' USING PigStorage(',');
DUMP res_ord;
