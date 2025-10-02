-- Initial database setup script
-- This script will run automatically when the MySQL container starts

USE tdt4225_db;

-- Create a sample table for testing
CREATE TABLE IF NOT EXISTS test_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO test_table (name) VALUES 
    ('Sample Entry 1'),
    ('Sample Entry 2');

-- Create additional tables as needed for your project
-- Example for transportation data based on porto.csv
CREATE TABLE IF NOT EXISTS trips (
    trip_id INT AUTO_INCREMENT PRIMARY KEY,
    taxi_id VARCHAR(50),
    timestamp DATETIME,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Grant privileges to the user
GRANT ALL PRIVILEGES ON tdt4225_db.* TO 'tdt4225_user'@'%';
FLUSH PRIVILEGES;