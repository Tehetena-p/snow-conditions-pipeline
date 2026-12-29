CREATE TABLE IF NOT EXISTS conditions (
    resort        TEXT NOT NULL,
    observed_at   TEXT NOT NULL,
    temperature_c REAL,
    snowfall_cm   REAL,
    snow_depth_m  REAL,
    wind_gust_kmh REAL,
    PRIMARY KEY (resort, observed_at)
);
