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

-- ===== BÀI 1 (Mục 5): Tổng thời gian trễ dương theo tháng =====
records = FOREACH dataset GENERATE (int)Month AS Month, ArrDelay, DepDelay;
grpd = GROUP records BY Month;
month_delay = FOREACH grpd {
    arr_pos = FILTER records BY ArrDelay > 0;
    dep_pos = FILTER records BY DepDelay > 0;
    GENERATE group AS Month,
             SUM(arr_pos.ArrDelay) AS ArrDelay,
             SUM(dep_pos.DepDelay) AS DepDelay;
};
month_sorted = ORDER month_delay BY Month ASC;
rmf /user/hadoopuser/bai1_month_delay;
STORE month_sorted INTO '/user/hadoopuser/bai1_month_delay' USING PigStorage(',');

-- ===== BÀI 2 (Mục 5): Tháng có tổng thời gian trễ lớn nhất (dùng valid) =====
rec = FOREACH valid GENERATE (int)Month AS Month, ArrDelay, DepDelay;
grp = GROUP rec BY Month;
totals = FOREACH grp {
    arr_pos = FILTER rec BY ArrDelay > 0;
    dep_pos = FILTER rec BY DepDelay > 0;
    GENERATE group AS Month,
             SUM(arr_pos.ArrDelay) AS SumArr,
             SUM(dep_pos.DepDelay) AS SumDep;
};
big_arr = ORDER totals BY SumArr DESC;
big_dep = ORDER totals BY SumDep DESC;
rmf /user/hadoopuser/bai2_max_arr;
rmf /user/hadoopuser/bai2_max_dep;
STORE big_arr INTO '/user/hadoopuser/bai2_max_arr' USING PigStorage(',');
STORE big_dep INTO '/user/hadoopuser/bai2_max_dep' USING PigStorage(',');

-- ===== BÀI 3 (Mục 5): 5 hãng bay có ArrDelay trung bình thấp nhất =====
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier,
    ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr,
    COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;
rmf /user/hadoopuser/bai3_best5_carrier;
STORE car_best5 INTO '/user/hadoopuser/bai3_best5_carrier' USING PigStorage(',');

-- ===== BÀI 4 (Mục 5): 10 sân bay xuất phát có tổng ArrDelay cao nhất =====
late = FILTER dataset BY ArrDelay IS NOT NULL AND ArrDelay > 0
       AND Origin IS NOT NULL AND Origin != '';
org_grp = GROUP late BY Origin;
org_tot = FOREACH org_grp GENERATE group AS Origin,
    SUM(late.ArrDelay) AS TotArrDelay,
    COUNT_STAR(late) AS NLate;
org_sorted = ORDER org_tot BY TotArrDelay DESC;
org_top10 = LIMIT org_sorted 10;
rmf /user/hadoopuser/bai4_top10_origin;
STORE org_top10 INTO '/user/hadoopuser/bai4_top10_origin' USING PigStorage(',');

-- ===== BÀI 5 (Mục 5): Tỷ lệ chuyến bay bị trễ theo tháng (bỏ chuyến hủy) =====
flights = FILTER dataset BY Cancelled != '1';
mo_raw = FOREACH flights GENERATE (int)Month AS M,
    (((ArrDelay IS NOT NULL AND ArrDelay > 0) OR
      (DepDelay IS NOT NULL AND DepDelay > 0)) ? 1 : 0) AS IsDelay;
mo_grp = GROUP mo_raw BY M;
mo_rate = FOREACH mo_grp GENERATE group AS Month,
    COUNT_STAR(mo_raw) AS NFlights,
    ROUND_TO(100.0 * SUM(mo_raw.IsDelay) / COUNT_STAR(mo_raw), 2) AS DelayPct;
mo_rate_sorted = ORDER mo_rate BY Month ASC;
rmf /user/hadoopuser/bai5_month_delay_rate;
STORE mo_rate_sorted INTO '/user/hadoopuser/bai5_month_delay_rate' USING PigStorage(',');
