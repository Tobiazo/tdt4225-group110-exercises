-- Initial database setup script
-- This script will run automatically when the MySQL container starts

USE tdt4225_db;

CREATE TABLE IF NOT EXISTS trip_positions (
    trip_position_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id INT,
    position_id INT,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id),
    FOREIGN KEY (position_id) REFERENCES positions(position_id)
);

CREATE TABLE IF NOT EXISTS positions (
    position_id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DOUBLE,
    longitude DOUBLE,
    timestamp DATETIME
);

CREATE TABLE IF NOT EXISTS trips (
    trip_id INT AUTO_INCREMENT PRIMARY KEY,
    call_type VARCHAR(1),
    Origin_call VARCHAR(50),
    Origin_stand INT,
    taxi_id VARCHAR(50),
    daytype VARCHAR(1),
    missing_data BOOLEAN
);

CREATE TABLE IF NOT EXISTS positions (
    position_id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DOUBLE,
    longitude DOUBLE
);

-- Create junction table with foreign keys after base tables exist
CREATE TABLE IF NOT EXISTS trip_positions (
    trip_position_id INT AUTO_INCREMENT PRIMARY KEY,
    trip_id INT,
    position_id INT,
    timestamp DATETIME,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id),
    FOREIGN KEY (position_id) REFERENCES positions(position_id)
);

-- Create indexes for better query performance

-- Indexes on foreign keys (essential for JOIN operations)
CREATE INDEX idx_trip_positions_trip_id ON trip_positions(trip_id);
CREATE INDEX idx_trip_positions_position_id ON trip_positions(position_id);

-- Index on timestamp for time-based queries
CREATE INDEX idx_trip_positions_timestamp ON trip_positions(timestamp);

-- Composite index for common time-range queries on specific trips
CREATE INDEX idx_trip_positions_trip_timestamp ON trip_positions(trip_id, timestamp);

-- Geospatial index for location-based queries
CREATE INDEX idx_positions_lat_lng ON positions(latitude, longitude);

-- Indexes on trips table for common filter operations
CREATE INDEX idx_trips_taxi_id ON trips(taxi_id);
CREATE INDEX idx_trips_call_type ON trips(call_type);
CREATE INDEX idx_trips_daytype ON trips(daytype);
CREATE INDEX idx_trips_origin_stand ON trips(Origin_stand);

-- Composite index for filtering trips by taxi and call type
CREATE INDEX idx_trips_taxi_call_type ON trips(taxi_id, call_type);

-- Grant privileges to the user
GRANT ALL PRIVILEGES ON tdt4225_db.* TO 'tdt4225_user'@'%';
FLUSH PRIVILEGES;