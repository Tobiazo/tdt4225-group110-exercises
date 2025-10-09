-- Initial database setup script
-- This script will run automatically when the MySQL container starts

USE tdt4225_db;

CREATE TABLE IF NOT EXISTS trips (
    trip_id BIGINT PRIMARY KEY,
    call_type VARCHAR(1),
    origin_call VARCHAR(50),
    origin_stand INT,
    taxi_id VARCHAR(50),
    daytype VARCHAR(1),
    missing_data BOOLEAN
);

CREATE TABLE IF NOT EXISTS positions (
    position_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id BIGINT,              
    longitude DOUBLE,
    latitude DOUBLE,
    timestamp DATETIME,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id)
);

CREATE INDEX idx_positions_trip_id ON positions(trip_id);
CREATE INDEX idx_positions_lat_lng ON positions(latitude, longitude);
CREATE INDEX idx_trips_taxi_id ON trips(taxi_id);
CREATE INDEX idx_trips_daytype ON trips(daytype);
CREATE INDEX idx_trips_call_type ON trips(call_type);
CREATE INDEX idx_positions_time_taxi ON positions(taxi_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_trips_taxi
    ON trips (taxi_id);

CREATE INDEX IF NOT EXISTS idx_trips_taxi_call
    ON trips (taxi_id, call_type);

CREATE INDEX IF NOT EXISTS idx_positions_trip_time
    ON positions (trip_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_positions_taxi_time
    ON positions (taxi_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_positions_tripid
    ON positions (trip_id);

ALTER TABLE positions
    ADD SPATIAL INDEX IF NOT EXISTS idx_positions_latlon (latitude, longitude);

GRANT ALL PRIVILEGES ON tdt4225_db.* TO 'tdt4225_user'@'%';
FLUSH PRIVILEGES;