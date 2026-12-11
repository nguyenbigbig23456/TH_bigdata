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

-- Bài tập 12: Kiểm tra năm có CancellationCode và phân bố nguyên nhân (A, B, C, D)
has_code = FILTER dataset BY CancellationCode IS NOT NULL
           AND CancellationCode != '' AND CancellationCode != 'NA';

g_yr = GROUP has_code BY (int)Year;
yr_cnt = FOREACH g_yr GENERATE group AS Year, COUNT_STAR(has_code) AS NWithCode;
yr_ord = ORDER yr_cnt BY Year ASC;
DUMP yr_ord;

g_yr_code = GROUP has_code BY ((int)Year, CancellationCode);
dist = FOREACH g_yr_code GENERATE FLATTEN(group) AS (Year, ReasonCode), COUNT_STAR(has_code) AS NFlights;
dist_ord = ORDER dist BY Year ASC, ReasonCode ASC;
DUMP dist_ord;
