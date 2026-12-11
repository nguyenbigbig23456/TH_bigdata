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

-- Bài tập 23: Đánh giá chất lượng dữ liệu (tỷ lệ thiếu ArrDelay hoặc DepDelay theo năm)
-- và so sánh 2 cách xử lý (loại bỏ null vs thay null bằng 0) cho ArrDelay trung bình
q = FOREACH dataset GENERATE (int)Year AS Year,
    ((ArrDelay IS NULL OR DepDelay IS NULL) ? 1 : 0) AS IsMissing,
    ArrDelay,
    (ArrDelay IS NULL ? 0 : ArrDelay) AS ArrDelayZero;
g_yr = GROUP q BY Year;
report = FOREACH g_yr GENERATE group AS Year,
    COUNT_STAR(q) AS TotalRows,
    SUM(q.IsMissing) AS MissingRows,
    ROUND_TO(100.0 * SUM(q.IsMissing) / COUNT_STAR(q), 2) AS MissingPct,
    ROUND_TO(AVG(q.ArrDelay), 2) AS AvgDropNull,
    ROUND_TO(AVG(q.ArrDelayZero), 2) AS AvgFillZero;
report_ord = ORDER report BY Year ASC;
DUMP report_ord;
