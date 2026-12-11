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

-- Bài tập 24: Tạo trường ngày yyyy-mm-dd, tìm Top 10 ngày đông nhất và 10 ngày ít nhất
with_date = FOREACH dataset GENERATE
    CONCAT(CONCAT(Year, '-'),
           CONCAT(((int)Month < 10 ? CONCAT('0', Month) : Month),
                  CONCAT('-', ((int)DayofMonth < 10 ? CONCAT('0', DayofMonth) : DayofMonth)))) AS FlightDate;
g_day = GROUP with_date BY FlightDate;
day_cnt = FOREACH g_day GENERATE group AS FlightDate, COUNT_STAR(with_date) AS NFlights;

top10_busiest = LIMIT (ORDER day_cnt BY NFlights DESC) 10;
top10_quietest = LIMIT (ORDER day_cnt BY NFlights ASC) 10;
DUMP top10_busiest;
DUMP top10_quietest;
