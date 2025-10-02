import csv
import json
from datetime import datetime
from DbConnector_Docker import DbConnector


class SimplePortoCleaner:
    """
    A simplified version of the Porto data cleaner for testing and development.
    Processes a small subset of data to validate the cleaning logic.
    """
    
    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor
    
    def validate_and_clean_sample(self, limit: int = 100):
        """
        Process only the first N rows for testing purposes.
        
        Args:
            limit: Number of rows to process
        """
        print(f"Processing first {limit} rows for validation...")
        
        processed = 0
        skipped = 0
        
        try:
            with open("porto.csv", 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for i, row in enumerate(reader):
                    if i >= limit:
                        break
                    
                    print(f"\nProcessing row {i+1}:")
                    print(f"  TRIP_ID: {row.get('TRIP_ID')}")
                    print(f"  TAXI_ID: {row.get('TAXI_ID')}")
                    print(f"  CALL_TYPE: {row.get('CALL_TYPE')}")
                    print(f"  TIMESTAMP: {row.get('TIMESTAMP')}")
                    
                    # Try to parse polyline
                    polyline = row.get('POLYLINE', '')
                    if polyline and polyline != '[]':
                        try:
                            coords = json.loads(polyline)
                            print(f"  Coordinates: {len(coords)} points")
                            if coords:
                                print(f"  First point: {coords[0]}")
                                print(f"  Last point: {coords[-1]}")
                        except json.JSONDecodeError:
                            print(f"  Invalid polyline format")
                            skipped += 1
                            continue
                    else:
                        print(f"  No coordinates")
                    
                    processed += 1
                
                print(f"\nValidation complete:")
                print(f"  Processed: {processed}")
                print(f"  Skipped: {skipped}")
                
        except Exception as e:
            print(f"Error during validation: {str(e)}")
    
    def check_database_schema(self):
        """Check if the database schema is properly set up."""
        print("Checking database schema...")
        
        try:
            # Check if tables exist
            tables = ['trips', 'positions', 'trip_positions']
            missing_tables = []
            
            for table in tables:
                self.cursor.execute(f"SHOW TABLES LIKE '{table}'")
                result = self.cursor.fetchone()
                if result:
                    print(f"✓ Table {table} exists")
                    
                    # Show table structure
                    self.cursor.execute(f"DESCRIBE {table}")
                    columns = self.cursor.fetchall()
                    print(f"  Columns: {[col[0] for col in columns]}")
                else:
                    print(f"✗ Table {table} does not exist")
                    missing_tables.append(table)
            
            if missing_tables:
                print(f"\n✗ Missing tables: {missing_tables}")
                return False
            
            # Check if we can insert a test record
            print("\nTesting database insertion...")
            
            # Test trip insertion
            test_query = """
                INSERT INTO trips (trip_id, call_type, taxi_id, timestamp, daytype, missing_data)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            test_values = (999999999999999999, 'C', 'TEST123', datetime.now(), 'A', False)  # Include timestamp
            
            self.cursor.execute(test_query, test_values)
            print("✓ Test trip insertion successful")
            
            # Test position insertion
            position_query = "INSERT INTO positions (longitude, latitude) VALUES (%s, %s)"
            self.cursor.execute(position_query, (-8.6, 41.15))
            position_id = self.cursor.lastrowid
            print(f"✓ Test position insertion successful (ID: {position_id})")
            
            # Test trip_positions insertion
            trip_pos_query = """
                INSERT INTO trip_positions (trip_id, position_id)
                VALUES (%s, %s)
            """
            self.cursor.execute(trip_pos_query, (999999999999999999, position_id))
            print("✓ Test trip_positions insertion successful")
            
            # Clean up test data
            self.cursor.execute("DELETE FROM trip_positions WHERE trip_id = 999999999999999999")
            self.cursor.execute("DELETE FROM trips WHERE trip_id = 999999999999999999")
            self.cursor.execute(f"DELETE FROM positions WHERE position_id = {position_id}")
            self.db_connection.commit()
            print("✓ Test data cleaned up")
            
            return True
            
        except Exception as e:
            print(f"Database schema check failed: {str(e)}")
            self.db_connection.rollback()
            return False
    
    def close_connection(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.db_connection:
            self.db_connection.close()


def main():
    """Main function for testing."""
    cleaner = SimplePortoCleaner()
    success = True
    
    try:
        # Check database first
        db_ok = cleaner.check_database_schema()
        if not db_ok:
            print("✗ Database schema validation failed")
            success = False
        
        # Validate sample data
        cleaner.validate_and_clean_sample(10)
        
        if success:
            print("\n✓ All tests passed successfully")
        else:
            print("\n✗ Some tests failed")
            
    except Exception as e:
        print(f"Error: {str(e)}")
        success = False
    finally:
        cleaner.close_connection()
    
    # Exit with proper code
    if not success:
        exit(1)


if __name__ == "__main__":
    main()