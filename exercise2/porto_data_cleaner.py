import json
import csv
from datetime import datetime, timedelta
from typing import List, Tuple, Optional

from DbConnector_Docker import DbConnector

class PortoDataCleaner:
    """
    Data cleaning and insertion script for Porto taxi data.

    Handles:
    - Data validation and cleaning
    - Polyline parsing
    - Batch insertion with error handling
    - Progress tracking
    """

    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor
        self.db_connection.autocommit = False

        # Statistics tracking
        self.stats = {
            'total_rows': 0,
            'processed_rows': 0,
            'skipped_rows': 0,
            'invalid_polylines': 0,
            'trips_inserted': 0,
            'positions_inserted': 0,
            'errors': {}
        }

    def log_error(self, error_message: str):
        """Increment counter for a specific error."""
        if error_message not in self.stats['errors']:
            self.stats['errors'][error_message] = 0
        self.stats['errors'][error_message] += 1

    def validate_trip_data(self, row: dict) -> Tuple[bool, str]:
        """Validate individual trip data for correctness."""
        try:
            trip_id = row.get("TRIP_ID")
            call_type = str(row.get("CALL_TYPE", "")).strip()
            origin_call = str(row.get("ORIGIN_CALL", "")).strip()
            origin_stand = row.get("ORIGIN_STAND")
            taxi_id = row.get("TAXI_ID")
            timestamp = row.get("TIMESTAMP")
            day_type = str(row.get("DAY_TYPE", "")).strip()
            missing_data = str(row.get("MISSING_DATA", "")).strip().lower()

            # TRIP_ID
            if not trip_id:
                return False, "Missing TRIP_ID"
            try:
                trip_id = int(trip_id)
                if trip_id <= 0:
                    return False, "Invalid TRIP_ID (must be positive integer)"
            except (ValueError, TypeError):
                return False, "Invalid TRIP_ID format (must be integer)"

            # CALL_TYPE
            if call_type not in ["A", "B", "C"]:
                return False, f"Invalid CALL_TYPE: {call_type}"

            # ORIGIN_CALL
            if call_type == "A":
                if origin_call in [None, "", "NULL"]:
                    return False, "ORIGIN_CALL must be set when CALL_TYPE = A"
                try:
                    int(origin_call)
                except (ValueError, TypeError):
                    return False, f"Invalid ORIGIN_CALL: {origin_call} (must be integer)"
            else:
                if origin_call not in [None, "", "NULL"]:
                    return False, f"ORIGIN_CALL must be NULL when CALL_TYPE = {call_type}"

            # ORIGIN_STAND
            if call_type == "B":
                if origin_stand in [None, "", "NULL"]:
                    return False, "ORIGIN_STAND must be set when CALL_TYPE = B"
                try:
                    int(origin_stand)
                except (ValueError, TypeError):
                    return False, f"Invalid ORIGIN_STAND: {origin_stand} (must be integer)"
            else:
                if origin_stand not in [None, "", "NULL"]:
                    return False, f"ORIGIN_STAND must be NULL when CALL_TYPE = {call_type}"

            # TAXI_ID
            if not taxi_id:
                return False, "Missing TAXI_ID"

            # TIMESTAMP
            if not timestamp:
                return False, "Missing TIMESTAMP"
            try:
                timestamp = int(timestamp)
                if timestamp < 0:
                    return False, "Invalid TIMESTAMP (must be non-negative)"
            except (ValueError, TypeError):
                return False, "Invalid TIMESTAMP format (must be integer)"

            # DAY_TYPE
            if day_type not in ["A", "B", "C"]:
                return False, f"Invalid DAY_TYPE: {day_type}"

            # MISSING_DATA
            if missing_data not in ["true", "false"]:
                return False, f"Invalid MISSING_DATA: {missing_data}"

            return True, ""
        except Exception as e:
            return False, f"Validation error: {str(e)}"

    def parse_polyline(self, polyline_str: str) -> List[Tuple[float, float]]:
        """Parse polyline string into list of (longitude, latitude) coordinates."""
        try:
            if not polyline_str or polyline_str.strip() in ['[]', '']:
                return []

            polyline_str = polyline_str.strip()
            if not polyline_str.startswith('['):
                return []

            coordinates = json.loads(polyline_str)
            if not isinstance(coordinates, list):
                return []

            valid_coords = []
            for coord in coordinates:
                if isinstance(coord, list) and len(coord) >= 2:
                    try:
                        lon, lat = float(coord[0]), float(coord[1])
                        if -180 <= lon <= 180 and -90 <= lat <= 90:
                            valid_coords.append((lon, lat))
                    except (ValueError, TypeError, IndexError):
                        continue
            return valid_coords

        except (json.JSONDecodeError, TypeError):
            self.stats['invalid_polylines'] += 1
            return []

    def clean_trip_data(self, row: dict) -> Optional[dict]:
        """Clean and standardize trip data."""
        try:
            is_valid, error_msg = self.validate_trip_data(row)
            if not is_valid:
                self.log_error(error_msg)
                return None

            cleaned_data = {
                'trip_id': int(row['TRIP_ID']),
                'call_type': row['CALL_TYPE'].strip(),
                'origin_call': row.get('ORIGIN_CALL', '').strip() or None,
                'origin_stand': int(row['ORIGIN_STAND']) if row.get('ORIGIN_STAND', '').strip() else None,
                'taxi_id': row['TAXI_ID'].strip(),
                'start_timestamp': datetime.fromtimestamp(int(row['TIMESTAMP'])),
                'day_type': str(row.get("DAY_TYPE", "")).strip(),
                'missing_data': row['MISSING_DATA'].strip().lower() == 'true',
                'coordinates': self.parse_polyline(row.get('POLYLINE', ''))
            }
            return cleaned_data

        except Exception as e:
            self.log_error(f"Data cleaning error: {str(e)}")
            return None

    def process_batch(self, batch_data: List[dict]) -> None:
        """Insert trips and positions in batch."""
        if not batch_data:
            return

        try:
            # Insert trips
            trip_values = [
                (
                    trip['trip_id'],
                    trip['call_type'],
                    trip['origin_call'],
                    trip['origin_stand'],
                    trip['taxi_id'],
                    trip['day_type'],
                    trip['missing_data']
                )
                for trip in batch_data
            ]
            trip_query = """
                INSERT IGNORE INTO trips 
                (trip_id, call_type, origin_call, origin_stand, taxi_id, daytype, missing_data)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.executemany(trip_query, trip_values)
            self.stats['trips_inserted'] += self.cursor.rowcount

            # Insert positions
            position_values = []
            for trip in batch_data:
                coords = trip['coordinates']
                if not coords:
                    continue
                timestamps = [
                    (
                        trip['trip_id'],
                        lon,
                        lat,
                        (trip['start_timestamp'] + timedelta(seconds=i * 15)).replace(microsecond=0)
                    )
                    for i, (lon, lat) in enumerate(coords)
                ]
                position_values.extend(timestamps)

            if position_values:
                position_query = """
                    INSERT INTO positions (trip_id, longitude, latitude, timestamp)
                    VALUES (%s, %s, %s, %s)
                """
                self.cursor.executemany(position_query, position_values)
                self.stats['positions_inserted'] += self.cursor.rowcount

            self.db_connection.commit()
            self.stats['processed_rows'] += len(batch_data)

        except Exception as e:
            self.db_connection.rollback()
            self.log_error(f"Batch processing error: {str(e)}")
            print(f"[ERROR] Batch rolled back due to error: {str(e)}")

    def clean_and_insert_data(self, csv_file_path: str, batch_size: int, commit_every: int = 10) -> None:
        """Clean and insert trip data from CSV in batches."""
        print("Starting data cleaning and insertion process...")
        print(f"Batch size: {batch_size}, Commit every {commit_every} batches")

        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                batch_data = []
                batch_counter = 0

                for row_count, row in enumerate(reader, start=1):
                    self.stats['total_rows'] += 1
                    cleaned_data = self.clean_trip_data(row)
                    if cleaned_data:
                        batch_data.append(cleaned_data)
                    else:
                        self.stats['skipped_rows'] += 1

                    if len(batch_data) >= batch_size:
                        self.process_batch(batch_data)
                        batch_data = []
                        batch_counter += 1

                        if batch_counter % commit_every == 0:
                            self.db_connection.commit()
                            print(f"[COMMIT] {batch_counter} batches committed.")
                        self.print_progress()

                # Final batch
                if batch_data:
                    print(f"Processing final batch ending at row {row_count}...")
                    self.process_batch(batch_data)
                    self.db_connection.commit()

            print("\nData processing completed!")
            self.print_final_stats()

        except FileNotFoundError:
            print(f"Error: File {csv_file_path} not found.")
        except Exception as e:
            print(f"Unexpected error while processing file: {str(e)}")

    def print_progress(self) -> None:
        """Print current processing progress."""
        print(
            f"Processed: {self.stats['processed_rows']}, "
            f"Skipped: {self.stats['skipped_rows']}, "
            f"Total: {self.stats['total_rows']}"
        )

    def print_final_stats(self) -> None:
        """Print final processing statistics."""
        print("\n" + "=" * 50)
        print("FINAL PROCESSING STATISTICS")
        print("=" * 50)
        print(f"Total rows read: {self.stats['total_rows']}")
        print(f"Rows processed: {self.stats['processed_rows']}")
        print(f"Rows skipped: {self.stats['skipped_rows']}")
        print(f"Invalid polylines: {self.stats['invalid_polylines']}")
        print(f"Trips inserted: {self.stats['trips_inserted']}")
        print(f"Positions inserted: {self.stats['positions_inserted']}")
        print(f"Errors encountered: {sum(self.stats['errors'].values())}")

        if self.stats['errors']:
            print("\nError counts by type:")
            for error_msg, count in self.stats['errors'].items():
                print(f"  {error_msg}: {count}")
        print("=" * 50)

    def close_connection(self) -> None:
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.db_connection:
            self.db_connection.close()

def main():
    cleaner = PortoDataCleaner()
    try:
        csv_file_path = "porto/porto.csv"
        cleaner.clean_and_insert_data(csv_file_path, batch_size=10000)
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
    finally:
        cleaner.close_connection()

if __name__ == "__main__":
    main()