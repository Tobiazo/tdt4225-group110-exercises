import csv
import json
import re
from datetime import datetime
from DbConnector_Docker import DbConnector
import pandas as pd
from typing import List, Tuple, Optional


class PortoDataCleaner:
    """
    A comprehensive data cleaning and insertion script for Porto taxi data.
    
    This script handles:
    - Data validation and cleaning
    - Polyline parsing and position extraction
    - Batch insertion with error handling
    - Progress tracking for large datasets
    """
    
    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor
        
        # Statistics tracking
        self.stats = {
            'total_rows': 0,
            'processed_rows': 0,
            'skipped_rows': 0,
            'invalid_polylines': 0,
            'trips_inserted': 0,
            'positions_inserted': 0,
            'trip_positions_inserted': 0,
            'errors': []
        }
    
    def validate_trip_data(self, row: dict) -> Tuple[bool, str]:
        """
        Validate individual trip data for completeness and correctness.
        
        Args:
            row: Dictionary containing trip data
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check required fields
            if not row.get('TRIP_ID'):
                return False, "Missing TRIP_ID"
            
            # Validate TRIP_ID format
            try:
                trip_id = int(row.get('TRIP_ID'))
                if trip_id <= 0:
                    return False, "Invalid TRIP_ID (must be positive)"
            except (ValueError, TypeError):
                return False, "Invalid TRIP_ID format (must be numeric)"
            
            if not row.get('TAXI_ID'):
                return False, "Missing TAXI_ID"
            
            if not row.get('TIMESTAMP'):
                return False, "Missing TIMESTAMP"
            
            # Validate CALL_TYPE
            call_type = row.get('CALL_TYPE', '').strip()
            if call_type not in ['A', 'B', 'C']:
                return False, f"Invalid CALL_TYPE: {call_type}"
            
            # Validate DAY_TYPE
            day_type = row.get('DAY_TYPE', '').strip()
            if day_type not in ['A', 'B', 'C']:
                return False, f"Invalid DAY_TYPE: {day_type}"
            
            # Validate MISSING_DATA
            missing_data = row.get('MISSING_DATA', '').strip().lower()
            if missing_data not in ['true', 'false']:
                return False, f"Invalid MISSING_DATA: {missing_data}"
            
            # Validate timestamp format
            try:
                timestamp = int(row.get('TIMESTAMP'))
                if timestamp < 0:
                    return False, "Invalid timestamp (negative)"
            except (ValueError, TypeError):
                return False, "Invalid timestamp format"
            
            # Validate ORIGIN_STAND if present
            origin_stand = row.get('ORIGIN_STAND', '').strip()
            if origin_stand and origin_stand != '':
                try:
                    int(origin_stand)
                except ValueError:
                    return False, f"Invalid ORIGIN_STAND: {origin_stand}"
            
            return True, ""
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def parse_polyline(self, polyline_str: str) -> List[Tuple[float, float]]:
        """
        Parse polyline string into list of (longitude, latitude) coordinates.
        
        Args:
            polyline_str: String representation of coordinate array
            
        Returns:
            List of (longitude, latitude) tuples
        """
        try:
            if not polyline_str or polyline_str.strip() == '[]' or polyline_str.strip() == '':
                return []
            
            # Clean the polyline string
            polyline_str = polyline_str.strip()
            
            # Handle malformed JSON by fixing common issues
            if not polyline_str.startswith('['):
                return []
            
            # Parse JSON
            coordinates = json.loads(polyline_str)
            
            if not isinstance(coordinates, list):
                return []
            
            # Validate and clean coordinates
            valid_coords = []
            for coord in coordinates:
                if isinstance(coord, list) and len(coord) >= 2:
                    try:
                        lon, lat = float(coord[0]), float(coord[1])
                        
                        # Basic validation for Porto coordinates
                        # Porto is roughly between -8.7 to -8.4 longitude and 41.0 to 41.3 latitude
                        if -9.0 <= lon <= -8.0 and 40.0 <= lat <= 42.0:
                            valid_coords.append((lon, lat))
                    except (ValueError, TypeError, IndexError):
                        continue
            
            return valid_coords
            
        except (json.JSONDecodeError, TypeError) as e:
            self.stats['invalid_polylines'] += 1
            return []
    
    def clean_trip_data(self, row: dict) -> Optional[dict]:
        """
        Clean and standardize trip data.
        
        Args:
            row: Raw row data from CSV
            
        Returns:
            Cleaned trip data or None if invalid
        """
        try:
            # Validate data first
            is_valid, error_msg = self.validate_trip_data(row)
            if not is_valid:
                self.stats['errors'].append(f"Row validation failed: {error_msg}")
                return None
            
            # Clean and convert data
            cleaned_data = {
                'trip_id': int(row['TRIP_ID']),
                'call_type': row['CALL_TYPE'].strip(),
                'origin_call': row.get('ORIGIN_CALL', '').strip() or None,
                'origin_stand': int(row['ORIGIN_STAND']) if row.get('ORIGIN_STAND', '').strip() else None,
                'taxi_id': row['TAXI_ID'].strip(),
                'timestamp': datetime.fromtimestamp(int(row['TIMESTAMP'])),
                'day_type': row['DAY_TYPE'].strip(),
                'missing_data': row['MISSING_DATA'].strip().lower() == 'true',
                'coordinates': self.parse_polyline(row.get('POLYLINE', ''))
            }
            
            return cleaned_data
            
        except Exception as e:
            self.stats['errors'].append(f"Data cleaning error: {str(e)}")
            return None
    
    def insert_trip(self, trip_data: dict) -> Optional[int]:
        """
        Insert trip data into database using INSERT IGNORE to handle potential duplicates.
        
        Args:
            trip_data: Cleaned trip data
            
        Returns:
            Trip ID if successful, None otherwise
        """
        try:
            query = """
                INSERT IGNORE INTO trips (trip_id, call_type, Origin_call, Origin_stand, 
                                        taxi_id, timestamp, daytype, missing_data)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            values = (
                trip_data['trip_id'],
                trip_data['call_type'],
                trip_data['origin_call'],
                trip_data['origin_stand'],
                trip_data['taxi_id'],
                trip_data['timestamp'],  # Now stored in trips table
                trip_data['day_type'],
                trip_data['missing_data']
            )
            
            self.cursor.execute(query, values)
            
            # Check if the row was actually inserted (affected_rows will be 0 for duplicates)
            if self.cursor.rowcount > 0:
                self.stats['trips_inserted'] += 1
            else:
                # Trip already exists - this is okay for our use case
                pass
                
            return trip_data['trip_id']
            
        except Exception as e:
            self.stats['errors'].append(f"Trip insertion error: {str(e)}")
            return None
    
    def insert_positions_batch(self, coordinates: List[Tuple[float, float]]) -> List[int]:
        """
        Insert position data in batch.
        
        Args:
            coordinates: List of (longitude, latitude) tuples
            
        Returns:
            List of position IDs
        """
        if not coordinates:
            return []
        
        try:
            query = "INSERT INTO positions (longitude, latitude) VALUES (%s, %s)"
            
            # Execute batch insert
            self.cursor.executemany(query, coordinates)
            
            # Get the inserted IDs
            last_id = self.cursor.lastrowid
            position_ids = list(range(last_id - len(coordinates) + 1, last_id + 1))
            
            self.stats['positions_inserted'] += len(coordinates)
            return position_ids
            
        except Exception as e:
            self.stats['errors'].append(f"Position insertion error: {str(e)}")
            return []
    
    def insert_trip_positions_batch(self, trip_id: int, position_ids: List[int]) -> bool:
        """
        Insert trip-position relationships in batch.
        
        Args:
            trip_id: Trip identifier
            position_ids: List of position identifiers
            
        Returns:
            Success status
        """
        if not position_ids:
            return True
        
        try:
            query = """
                INSERT INTO trip_positions (trip_id, position_id)
                VALUES (%s, %s)
            """
            
            # Create values for batch insert
            values = [(trip_id, pos_id) for pos_id in position_ids]
            
            self.cursor.executemany(query, values)
            self.stats['trip_positions_inserted'] += len(position_ids)
            return True
            
        except Exception as e:
            self.stats['errors'].append(f"Trip-position insertion error: {str(e)}")
            return False
    
    def process_batch(self, batch_data: List[dict]) -> None:
        """
        Process a batch of trip data.
        
        Args:
            batch_data: List of cleaned trip data
        """
        try:
            for trip_data in batch_data:
                # Insert trip
                trip_id = self.insert_trip(trip_data)
                if trip_id is None:
                    continue
                
                # Insert positions if coordinates exist
                if trip_data['coordinates']:
                    position_ids = self.insert_positions_batch(trip_data['coordinates'])
                    if position_ids:
                        self.insert_trip_positions_batch(trip_id, position_ids)
                
                self.stats['processed_rows'] += 1
            
            # Commit the batch
            self.db_connection.commit()
            
        except Exception as e:
            self.db_connection.rollback()
            self.stats['errors'].append(f"Batch processing error: {str(e)}")
    
    def clean_and_insert_data(self, csv_file_path: str, batch_size: int = 1000) -> None:
        """
        Main method to clean and insert data from CSV file.
        
        Args:
            csv_file_path: Path to the CSV file
            batch_size: Number of records to process in each batch
        """
        print("Starting data cleaning and insertion process...")
        print(f"Batch size: {batch_size}")
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                # Use csv.DictReader for better handling of quoted fields
                reader = csv.DictReader(file)
                
                batch_data = []
                row_count = 0
                
                for row in reader:
                    self.stats['total_rows'] += 1
                    row_count += 1
                    
                    # Clean the data
                    cleaned_data = self.clean_trip_data(row)
                    
                    if cleaned_data is not None:
                        batch_data.append(cleaned_data)
                    else:
                        self.stats['skipped_rows'] += 1
                    
                    # Process batch when it reaches the specified size
                    if len(batch_data) >= batch_size:
                        self.process_batch(batch_data)
                        batch_data = []
                        
                        # Print progress
                        if row_count % (batch_size * 10) == 0:
                            self.print_progress()
                
                # Process remaining data
                if batch_data:
                    self.process_batch(batch_data)
                
                print("\nData processing completed!")
                self.print_final_stats()
                
        except FileNotFoundError:
            print(f"Error: File {csv_file_path} not found.")
        except Exception as e:
            print(f"Error processing file: {str(e)}")
    
    def print_progress(self) -> None:
        """Print current processing progress."""
        print(f"Processed: {self.stats['processed_rows']}, "
              f"Skipped: {self.stats['skipped_rows']}, "
              f"Total: {self.stats['total_rows']}")
    
    def print_final_stats(self) -> None:
        """Print final processing statistics."""
        print("\n" + "="*50)
        print("FINAL PROCESSING STATISTICS")
        print("="*50)
        print(f"Total rows read: {self.stats['total_rows']}")
        print(f"Rows processed: {self.stats['processed_rows']}")
        print(f"Rows skipped: {self.stats['skipped_rows']}")
        print(f"Invalid polylines: {self.stats['invalid_polylines']}")
        print(f"Trips inserted: {self.stats['trips_inserted']}")
        print(f"Positions inserted: {self.stats['positions_inserted']}")
        print(f"Trip-positions inserted: {self.stats['trip_positions_inserted']}")
        print(f"Errors encountered: {len(self.stats['errors'])}")
        
        if self.stats['errors']:
            print("\nFirst 10 errors:")
            for i, error in enumerate(self.stats['errors'][:10]):
                print(f"  {i+1}. {error}")
        
        print("="*50)
    
    def close_connection(self) -> None:
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.db_connection:
            self.db_connection.close()


def main():
    """Main execution function."""
    # Initialize the cleaner
    cleaner = PortoDataCleaner()
    
    try:
        # Define the path to the CSV file
        csv_file_path = "porto.csv"
        
        # Start the cleaning and insertion process
        # Using smaller batch size for memory efficiency with large dataset
        cleaner.clean_and_insert_data(csv_file_path, batch_size=500)
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
    finally:
        # Always close the connection
        cleaner.close_connection()


if __name__ == "__main__":
    main()