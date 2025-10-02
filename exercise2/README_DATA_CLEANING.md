# Porto Data Cleaning and Database Insertion

This directory contains Python scripts for cleaning and inserting Porto taxi data into a MySQL database.

## Files Overview

### Main Scripts
- **`porto_data_cleaner.py`** - Main production script for cleaning and inserting all Porto data
- **`porto_test_cleaner.py`** - Testing script for validating database schema and processing small samples
- **`porto_data_analyzer.py`** - Data analysis script to understand data quality and structure

### Configuration Files
- **`DbConnector_Docker.py`** - Database connector for Docker environment
- **`requirements.txt`** - Python package dependencies

## Data Structure

The Porto dataset (`porto.csv`) contains the following columns:
- `TRIP_ID` - Unique identifier for each trip
- `CALL_TYPE` - Type of call (A, B, or C)
- `ORIGIN_CALL` - Original call identifier (may be empty)
- `ORIGIN_STAND` - Origin taxi stand identifier (may be empty)
- `TAXI_ID` - Unique taxi identifier
- `TIMESTAMP` - Unix timestamp of trip start
- `DAY_TYPE` - Day type classification (A, B, or C)
- `MISSING_DATA` - Boolean flag indicating missing GPS data
- `POLYLINE` - JSON array of GPS coordinates [longitude, latitude]

## Database Schema

The data is inserted into three main tables:

### `trips` table
```sql
- trip_id (INT, PRIMARY KEY)
- call_type (VARCHAR(1))
- Origin_call (VARCHAR(50))
- Origin_stand (INT)
- taxi_id (VARCHAR(50))
- daytype (VARCHAR(1))
- missing_data (BOOLEAN)
```

### `positions` table
```sql
- position_id (INT, AUTO_INCREMENT PRIMARY KEY)
- latitude (DOUBLE)
- longitude (DOUBLE)
```

### `trip_positions` table
```sql
- trip_position_id (INT, AUTO_INCREMENT PRIMARY KEY)
- trip_id (INT, FOREIGN KEY)
- position_id (INT, FOREIGN KEY)
- timestamp (DATETIME)
```

## Data Cleaning Process

The cleaning process handles:

1. **Data Validation**
   - Validates required fields (TRIP_ID, TAXI_ID, TIMESTAMP)
   - Checks valid values for CALL_TYPE and DAY_TYPE
   - Validates timestamp format and range
   - Validates ORIGIN_STAND numeric format

2. **Polyline Processing**
   - Parses JSON coordinate arrays
   - Validates coordinate format and geographic bounds
   - Filters invalid coordinates outside Porto region

3. **Data Transformation**
   - Converts timestamps from Unix to datetime
   - Normalizes boolean values
   - Handles empty/null values appropriately

4. **Database Insertion**
   - Batch processing for performance
   - Transaction management with rollback on errors
   - Foreign key relationship management

## Usage Instructions

### 1. Environment Setup

Make sure Docker is running and the database is initialized:
```bash
docker-compose up -d
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Data Analysis (Recommended First Step)

Analyze the data structure and quality:
```bash
python porto_data_analyzer.py
```

This will provide insights into:
- Data quality issues
- Statistical distribution of values
- Recommendations for cleaning

### 4. Test Database Schema

Validate database connectivity and schema:
```bash
python porto_test_cleaner.py
```

This will:
- Check database table structure
- Test insert/delete operations
- Validate first 10 rows of data

### 5. Run Full Data Cleaning

Process the complete dataset:
```bash
python porto_data_cleaner.py
```

**⚠️ Warning**: This will process ~1.7M records and may take several hours to complete.

## Configuration Options

### Batch Size
Modify the batch size in `porto_data_cleaner.py`:
```python
cleaner.clean_and_insert_data(csv_file_path, batch_size=500)
```

- Smaller batch sizes use less memory but are slower
- Larger batch sizes are faster but use more memory
- Recommended: 500-1000 for large datasets

### Geographic Validation
The scripts validate coordinates for Porto region:
- Longitude: -9.0 to -8.0
- Latitude: 40.0 to 42.0

Modify these bounds in `parse_polyline()` method if needed.

### Database Connection
Configure database connection in `DbConnector_Docker.py` or set environment variables:
```bash
export DB_HOST=localhost
export DB_DATABASE=tdt4225_db
export DB_USER=tdt4225_user
export DB_PASSWORD=tdt4225_password
export DB_PORT=3306
```

## Performance Optimization

### For Large Datasets:
1. **Use smaller batch sizes** (500-1000) to prevent memory issues
2. **Monitor database connections** - ensure connection pooling if needed
3. **Consider indexing** - indexes are created in `init.sql`
4. **Process in chunks** - can split CSV file if needed

### Memory Usage:
- Each batch holds coordinates in memory before insertion
- Monitor RAM usage during processing
- Reduce batch size if memory issues occur

## Error Handling

The scripts provide comprehensive error tracking:

- **Validation errors** - Invalid data format or values
- **Database errors** - Connection or insertion failures
- **JSON parsing errors** - Malformed coordinate data
- **Geographic errors** - Coordinates outside expected bounds

All errors are logged and displayed in final statistics.

## Monitoring Progress

The main cleaner displays progress every 10 batches:
```
Processed: 5000, Skipped: 150, Total: 5150
```

Final statistics include:
- Total rows processed/skipped
- Database records inserted
- Error summary and details

## Troubleshooting

### Common Issues:

1. **Database Connection Failed**
   - Check Docker container is running
   - Verify connection parameters
   - Ensure database initialization completed

2. **Memory Issues**
   - Reduce batch size
   - Check available system RAM
   - Consider processing data in chunks

3. **Slow Performance**
   - Increase batch size (if memory allows)
   - Check database indexes
   - Monitor disk I/O

4. **Data Quality Issues**
   - Run analyzer first to understand data
   - Check error logs for specific issues
   - Adjust validation criteria if needed

### Recovery from Interruption:

If the process is interrupted:
1. Check how many records were inserted
2. Identify the last processed trip_id
3. Resume from that point or restart (duplicate handling needed)

## Example Usage

```bash
# Step 1: Analyze data
python porto_data_analyzer.py

# Step 2: Test setup
python porto_test_cleaner.py

# Step 3: Process data
python porto_data_cleaner.py
```

## Data Validation Queries

After insertion, validate data with SQL queries:

```sql
-- Check record counts
SELECT COUNT(*) FROM trips;
SELECT COUNT(*) FROM positions;
SELECT COUNT(*) FROM trip_positions;

-- Check data distribution
SELECT call_type, COUNT(*) FROM trips GROUP BY call_type;
SELECT daytype, COUNT(*) FROM trips GROUP BY daytype;

-- Check coordinate ranges
SELECT MIN(latitude), MAX(latitude), MIN(longitude), MAX(longitude) FROM positions;

-- Check trip with most positions
SELECT t.trip_id, COUNT(tp.position_id) as position_count
FROM trips t
JOIN trip_positions tp ON t.trip_id = tp.trip_id
GROUP BY t.trip_id
ORDER BY position_count DESC
LIMIT 10;
```

## Notes

- The dataset is large (~1.7M records) and processing time varies by system
- Database storage requirements: expect several GB for complete dataset
- GPS coordinates represent actual taxi routes in Porto, Portugal
- Some trips may have no GPS data (empty polylines) - these are still inserted as trips