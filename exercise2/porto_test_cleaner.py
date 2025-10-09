import json
from datetime import datetime
from DbConnector_Docker import DbConnector


class SimplePortoCleaner:
    """
    Strict Porto database schema validator.
    Ensures correct tables and columns (no more, no less),
    and performs a basic insert test using the 2025 Porto schema.
    """

    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor

    def check_database_schema(self):
        print("Checking database schema...")

        try:
            expected_schema = {
                "trips": [
                    'trip_id', 'call_type', 'origin_call', 'origin_stand',
                    'taxi_id', 'daytype', 'missing_data'
                ],
                "positions": [
                    'position_id', 'trip_id', 'longitude', 'latitude', 'timestamp'
                ]
            }

            missing_tables = []
            schema_mismatch = False

            # --- TABLE CHECK ---
            for table, expected_columns in expected_schema.items():
                self.cursor.execute(f"SHOW TABLES LIKE '{table}'")
                result = self.cursor.fetchone()

                if not result:
                    print(f"✗ Table '{table}' does not exist.")
                    missing_tables.append(table)
                    continue

                print(f"✓ Table '{table}' exists.")
                self.cursor.execute(f"DESCRIBE {table}")
                actual_columns = [col[0] for col in self.cursor.fetchall()]
                print(f"  Columns found: {actual_columns}")

                # --- COLUMN VALIDATION ---
                missing_cols = [c for c in expected_columns if c not in actual_columns]
                extra_cols = [c for c in actual_columns if c not in expected_columns]

                if missing_cols or extra_cols:
                    schema_mismatch = True
                    if missing_cols:
                        print(f"  ✗ Missing columns in '{table}': {missing_cols}")
                    if extra_cols:
                        print(f"  ✗ Extra columns in '{table}': {extra_cols}")
                else:
                    print(f"  ✓ Column structure for '{table}' is correct.")

            if missing_tables:
                print(f"\n✗ Missing tables: {missing_tables}")
                return False

            if schema_mismatch:
                print("\n✗ Table structure mismatch detected — please fix columns.")
                return False

            # --- INSERT TESTS ---
            print("\nTesting database insertion...")

            test_trip_id = 999999999999999999
            insert_trip_query = """
                INSERT INTO trips (trip_id, call_type, origin_call, origin_stand, taxi_id, daytype, missing_data)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            test_trip_values = (
                test_trip_id,
                'A',             # CALL_TYPE: Central dispatch
                '31509',     # ORIGIN_CALL: only valid when CALL_TYPE = 'A'
                None,            # ORIGIN_STAND: NULL since not 'B'
                'TX_TEST_001',   # TAXI_ID
                'A',             # DAYTYPE: Normal day
                False            # MISSING_DATA: Complete data
            )

            self.cursor.execute(insert_trip_query, test_trip_values)
            print("✓ Test trip insertion successful.")

            insert_pos_query = """
                INSERT INTO positions (trip_id, longitude, latitude, timestamp)
                VALUES (%s, %s, %s, %s)
            """
            test_position_values = (
                test_trip_id,
                -8.61099,
                41.14557,
                datetime.now()
            )

            self.cursor.execute(insert_pos_query, test_position_values)
            position_id = self.cursor.lastrowid
            print(f"✓ Test position insertion successful (position_id={position_id}).")
            self.db_connection.commit()

            # --- CLEANUP TEST DATA ---
            self.cursor.execute("DELETE FROM positions WHERE trip_id = %s", (test_trip_id,))
            self.cursor.execute("DELETE FROM trips WHERE trip_id = %s", (test_trip_id,))
            self.db_connection.commit()
            print("✓ Test data cleaned up successfully.")
            return True

        except Exception as e:
            print(f"Database schema check failed: {e}")
            self.db_connection.rollback()
            return False

    def close_connection(self):
        """Close the database connection gracefully."""
        if self.cursor:
            self.cursor.close()
        if self.db_connection:
            self.db_connection.close()
        print("Database connection closed.")

def main():
    """Main entry point for schema validation."""
    cleaner = SimplePortoCleaner()
    success = True

    try:
        db_ok = cleaner.check_database_schema()
        if not db_ok:
            print("✗ Database schema validation failed.")
            success = False
        else:
            print("\nDatabase schema validated successfully.")

    except Exception as e:
        print(f"Error: {e}")
        success = False
    finally:
        cleaner.close_connection()

    if not success:
        exit(1)

if __name__ == "__main__":
    main()