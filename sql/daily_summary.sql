SELECT resort,
       date(observed_at)             AS day,
       ROUND(MIN(temperature_c), 1)  AS min_c,
       ROUND(MAX(temperature_c), 1)  AS max_c,
       ROUND(SUM(snowfall_cm), 1)    AS new_snow_cm,
       ROUND(MAX(snow_depth_m), 2)   AS depth_m,
       ROUND(MAX(wind_gust_kmh), 0)  AS max_gust_kmh
FROM conditions
GROUP BY resort, day
ORDER BY day, resort;
