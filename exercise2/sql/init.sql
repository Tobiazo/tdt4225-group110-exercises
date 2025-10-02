-- Initial database setup script
-- This script will run automatically when the MySQL container starts

USE tdt4225_db;

-- Create base tables first (no foreign key dependencies)

CREATE TABLE IF NOT EXISTS trips (
    trip_id BIGINT PRIMARY KEY,  -- Use the actual trip ID from CSV, not auto-increment
    call_type VARCHAR(1),
    Origin_call VARCHAR(50),
    Origin_stand INT,
    taxi_id VARCHAR(50),
    timestamp DATETIME,  -- Trip start timestamp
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
    trip_id BIGINT,  -- Match the trip_id type
    position_id INT,
    FOREIGN KEY (trip_id) REFERENCES trips(trip_id),
    FOREIGN KEY (position_id) REFERENCES positions(position_id)
);

-- Create indexes for better query performance
-- Note: MySQL doesn't support IF NOT EXISTS for indexes, but we can use CREATE INDEX without it
-- since the init script should only run once on fresh database

-- Indexes on foreign keys (essential for JOIN operations)
CREATE INDEX idx_trip_positions_trip_id ON trip_positions(trip_id);
CREATE INDEX idx_trip_positions_position_id ON trip_positions(position_id);

-- Geospatial index for location-based queries (composite for both lat/lon lookups)
CREATE INDEX idx_positions_lat_lng ON positions(latitude, longitude);
CREATE INDEX idx_positions_lng_lat ON positions(longitude, latitude);

-- Indexes on trips table for common filter operations
CREATE INDEX idx_trips_taxi_id ON trips(taxi_id);
CREATE INDEX idx_trips_call_type ON trips(call_type);
CREATE INDEX idx_trips_daytype ON trips(daytype);
CREATE INDEX idx_trips_origin_stand ON trips(Origin_stand);
CREATE INDEX idx_trips_timestamp ON trips(timestamp);  -- Index on trip timestamp

-- Composite indexes for common query patterns
CREATE INDEX idx_trips_taxi_call_type ON trips(taxi_id, call_type);
CREATE INDEX idx_trips_call_day_type ON trips(call_type, daytype);
CREATE INDEX idx_trips_taxi_day_type ON trips(taxi_id, daytype);
CREATE INDEX idx_trips_taxi_timestamp ON trips(taxi_id, timestamp);  -- For taxi activity over time
CREATE INDEX idx_trips_timestamp_call_type ON trips(timestamp, call_type);  -- For temporal analysis by call type

-- Additional performance indexes
CREATE INDEX idx_trips_missing_data ON trips(missing_data);

-- Grant privileges to the user
GRANT ALL PRIVILEGES ON tdt4225_db.* TO 'tdt4225_user'@'%';
FLUSH PRIVILEGES;