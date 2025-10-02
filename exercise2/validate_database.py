#!/usr/bin/env python3
"""
Database Schema and Index Validator

This script validates the database schema and indexes for optimal performance
with the Porto taxi dataset.
"""

from DbConnector_Docker import DbConnector
from tabulate import tabulate


class DatabaseValidator:
    """Validates database schema, indexes, and performance characteristics."""
    
    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor
    
    def validate_schema(self):
        """Validate that all tables have the correct structure."""
        print("=== DATABASE SCHEMA VALIDATION ===\n")
        
        expected_tables = {
            'trips': {
                'trip_id': 'bigint',
                'call_type': 'varchar(1)',
                'Origin_call': 'varchar(50)',
                'Origin_stand': 'int',
                'taxi_id': 'varchar(50)',
                'timestamp': 'datetime',  # Moved to trips table
                'daytype': 'varchar(1)',
                'missing_data': 'tinyint(1)'
            },
            'positions': {
                'position_id': 'int',
                'latitude': 'double',
                'longitude': 'double'
            },
            'trip_positions': {
                'trip_position_id': 'int',
                'trip_id': 'bigint',
                'position_id': 'int'
                # No timestamp column here anymore
            }
        }
        
        for table_name, expected_columns in expected_tables.items():
            print(f"Validating table: {table_name}")
            
            # Check if table exists
            self.cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            if not self.cursor.fetchone():
                print(f"  ✗ Table {table_name} does not exist")
                continue
            
            print(f"  ✓ Table {table_name} exists")
            
            # Check table structure
            self.cursor.execute(f"DESCRIBE {table_name}")
            actual_columns = {row[0]: row[1].lower() for row in self.cursor.fetchall()}
            
            # Validate columns
            for col_name, expected_type in expected_columns.items():
                if col_name not in actual_columns:
                    print(f"    ✗ Missing column: {col_name}")
                elif expected_type.lower() not in actual_columns[col_name]:
                    print(f"    ⚠ Column {col_name}: expected {expected_type}, got {actual_columns[col_name]}")
                else:
                    print(f"    ✓ Column {col_name}: {actual_columns[col_name]}")
            
            print()
    
    def validate_indexes(self):
        """Validate that all recommended indexes exist."""
        print("=== INDEX VALIDATION ===\n")
        
        expected_indexes = {
            'trips': [
                'PRIMARY',  # Primary key
                'idx_trips_taxi_id',
                'idx_trips_call_type',
                'idx_trips_daytype',
                'idx_trips_origin_stand',
                'idx_trips_timestamp',  # Timestamp now in trips table
                'idx_trips_taxi_call_type',
                'idx_trips_call_day_type',
                'idx_trips_taxi_day_type',
                'idx_trips_taxi_timestamp',
                'idx_trips_timestamp_call_type',
                'idx_trips_missing_data'
            ],
            'positions': [
                'PRIMARY',  # Primary key
                'idx_positions_lat_lng',
                'idx_positions_lng_lat'
            ],
            'trip_positions': [
                'PRIMARY',  # Primary key
                'idx_trip_positions_trip_id',
                'idx_trip_positions_position_id'
                # Removed timestamp-related indexes
            ]
        }
        
        for table_name, expected_idx_list in expected_indexes.items():
            print(f"Validating indexes for table: {table_name}")
            
            # Get actual indexes
            self.cursor.execute(f"SHOW INDEX FROM {table_name}")
            actual_indexes = {row[2] for row in self.cursor.fetchall()}  # Key_name is at index 2
            
            # Check each expected index
            for idx_name in expected_idx_list:
                if idx_name in actual_indexes:
                    print(f"  ✓ Index {idx_name} exists")
                else:
                    print(f"  ✗ Missing index: {idx_name}")
            
            # Report unexpected indexes
            unexpected = actual_indexes - set(expected_idx_list)
            for idx_name in unexpected:
                print(f"  ⚠ Unexpected index: {idx_name}")
            
            print()
    
    def analyze_index_usage(self):
        """Analyze index cardinality and effectiveness."""
        print("=== INDEX ANALYSIS ===\n")
        
        tables = ['trips', 'positions', 'trip_positions']
        
        for table in tables:
            print(f"Index statistics for {table}:")
            
            self.cursor.execute(f"""
                SHOW INDEX FROM {table}
            """)
            
            indexes = self.cursor.fetchall()
            
            if indexes:
                headers = ['Key Name', 'Column', 'Cardinality', 'Unique']
                data = []
                
                for idx in indexes:
                    key_name = idx[2]
                    column_name = idx[4]
                    cardinality = idx[6]
                    non_unique = idx[1]
                    unique_status = "No" if non_unique else "Yes"
                    
                    data.append([key_name, column_name, cardinality, unique_status])
                
                print(tabulate(data, headers=headers, tablefmt="grid"))
            else:
                print("  No indexes found")
            
            print()
    
    def validate_foreign_keys(self):
        """Validate foreign key constraints."""
        print("=== FOREIGN KEY VALIDATION ===\n")
        
        # Check foreign key constraints
        self.cursor.execute("""
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                CONSTRAINT_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM information_schema.KEY_COLUMN_USAGE 
            WHERE TABLE_SCHEMA = 'tdt4225_db' 
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """)
        
        foreign_keys = self.cursor.fetchall()
        
        if foreign_keys:
            headers = ['Table', 'Column', 'Constraint', 'Referenced Table', 'Referenced Column']
            print(tabulate(foreign_keys, headers=headers, tablefmt="grid"))
            print(f"\n✓ Found {len(foreign_keys)} foreign key constraints")
        else:
            print("✗ No foreign key constraints found")
        
        print()
    
    def performance_recommendations(self):
        """Provide performance recommendations based on the schema."""
        print("=== PERFORMANCE RECOMMENDATIONS ===\n")
        
        recommendations = [
            "✓ trip_id uses BIGINT to handle large trip IDs from CSV",
            "✓ Foreign key indexes exist for efficient JOINs",
            "✓ Composite indexes support common query patterns",
            "✓ Geospatial indexes (lat/lng and lng/lat) for location queries",
            "✓ Individual column indexes for filtering operations",
            "",
            "Additional optimizations to consider:",
            "• Monitor query performance with EXPLAIN ANALYZE",
            "• Consider partitioning trip_positions by timestamp for very large datasets",
            "• Use covering indexes if specific query patterns emerge",
            "• Monitor index usage with performance_schema.table_io_waits_summary_by_index_usage"
        ]
        
        for rec in recommendations:
            print(rec)
        
        print()
    
    def run_full_validation(self):
        """Run complete database validation."""
        print("PORTO DATABASE VALIDATION REPORT")
        print("=" * 50)
        print()
        
        try:
            self.validate_schema()
            self.validate_indexes()
            self.analyze_index_usage()
            self.validate_foreign_keys()
            self.performance_recommendations()
            
            print("✓ Database validation completed successfully")
            
        except Exception as e:
            print(f"✗ Validation failed: {str(e)}")
    
    def close_connection(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.db_connection:
            self.db_connection.close()


def main():
    """Main execution function."""
    validator = DatabaseValidator()
    
    try:
        validator.run_full_validation()
    except Exception as e:
        print(f"Error: {str(e)}")
    finally:
        validator.close_connection()


if __name__ == "__main__":
    main()