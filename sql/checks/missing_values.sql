SELECT COUNT(*) FROM conditions
WHERE temperature_c IS NULL OR snowfall_cm IS NULL
   OR snow_depth_m IS NULL OR wind_gust_kmh IS NULL;
