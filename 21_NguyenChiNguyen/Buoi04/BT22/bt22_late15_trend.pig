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

-- Bài tập 22: Tỷ lệ chuyến bay có ArrDelay > 15 phút theo năm (1987-1996)
-- Quy ước: Loại chuyến hủy (Cancelled == '1') và bản ghi thiếu ArrDelay (IS NULL) khỏi mẫu số
analyzed = FILTER dataset BY Cancelled != '1' AND ArrDelay IS NOT NULL;
flagged = FOREACH analyzed GENERATE (int)Year AS Year, (ArrDelay > 15 ? 1 : 0) AS IsLate15;
g_yr = GROUP flagged BY Year;
trend = FOREACH g_yr GENERATE group AS Year,
    COUNT_STAR(flagged) AS AnalyzedFlights,
    SUM(flagged.IsLate15) AS Late15Flights,
    ROUND_TO(100.0 * SUM(flagged.IsLate15) / COUNT_STAR(flagged), 2) AS Late15Pct;
trend_ord = ORDER trend BY Year ASC;
rmf /user/hadoopuser/bt22_late15_trend;
STORE trend_ord INTO '/user/hadoopuser/bt22_late15_trend' USING PigStorage(',');
DUMP trend_ord;
