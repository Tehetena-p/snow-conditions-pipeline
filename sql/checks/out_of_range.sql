SELECT COUNT(*) FROM conditions
WHERE temperature_c NOT BETWEEN -55 AND 45
   OR snowfall_cm < 0 OR snow_depth_m < 0 OR wind_gust_kmh < 0;
