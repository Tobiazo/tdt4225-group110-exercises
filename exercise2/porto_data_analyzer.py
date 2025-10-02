import csv
import json
import pandas as pd
from collections import Counter
from datetime import datetime


class PortoDataAnalyzer:
    """
    Analyze the Porto dataset to understand data quality and structure
    before implementing the cleaning process.
    """
    
    def __init__(self, csv_file_path: str = "porto.csv"):
        self.csv_file_path = csv_file_path
        self.stats = {
            'total_rows': 0,
            'call_types': Counter(),
            'day_types': Counter(),
            'missing_data': Counter(),
            'empty_polylines': 0,
            'invalid_polylines': 0,
            'coordinate_counts': [],
            'taxi_ids': set(),
            'origin_stands': Counter(),
            'timestamps': [],
            'errors': []
        }
    
    def analyze_sample(self, sample_size: int = 10000):
        """
        Analyze a sample of the data to understand its structure and quality.
        
        Args:
            sample_size: Number of rows to analyze
        """
        print(f"Analyzing first {sample_size} rows of {self.csv_file_path}...")
        
        try:
            with open(self.csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for i, row in enumerate(reader):
                    if i >= sample_size:
                        break
                    
                    self.stats['total_rows'] += 1
                    self._analyze_row(row, i)
                
                self._print_analysis_results()
                
        except Exception as e:
            print(f"Error analyzing data: {str(e)}")
    
    def _analyze_row(self, row: dict, row_num: int):
        """Analyze individual row."""
        try:
            # Analyze CALL_TYPE
            call_type = row.get('CALL_TYPE', '').strip()
            self.stats['call_types'][call_type] += 1
            
            # Analyze DAY_TYPE
            day_type = row.get('DAY_TYPE', '').strip()
            self.stats['day_types'][day_type] += 1
            
            # Analyze MISSING_DATA
            missing_data = row.get('MISSING_DATA', '').strip()
            self.stats['missing_data'][missing_data] += 1
            
            # Analyze TAXI_ID
            taxi_id = row.get('TAXI_ID', '').strip()
            if taxi_id:
                self.stats['taxi_ids'].add(taxi_id)
            
            # Analyze ORIGIN_STAND
            origin_stand = row.get('ORIGIN_STAND', '').strip()
            if origin_stand:
                self.stats['origin_stands'][origin_stand] += 1
            
            # Analyze TIMESTAMP
            timestamp = row.get('TIMESTAMP', '').strip()
            if timestamp:
                try:
                    ts = int(timestamp)
                    self.stats['timestamps'].append(ts)
                except ValueError:
                    self.stats['errors'].append(f"Row {row_num}: Invalid timestamp '{timestamp}'")
            
            # Analyze POLYLINE
            polyline = row.get('POLYLINE', '').strip()
            if not polyline or polyline == '[]':
                self.stats['empty_polylines'] += 1
            else:
                try:
                    coords = json.loads(polyline)
                    if isinstance(coords, list):
                        self.stats['coordinate_counts'].append(len(coords))
                    else:
                        self.stats['invalid_polylines'] += 1
                except json.JSONDecodeError:
                    self.stats['invalid_polylines'] += 1
                    if len(self.stats['errors']) < 10:  # Limit error collection
                        self.stats['errors'].append(f"Row {row_num}: Invalid polyline JSON")
            
        except Exception as e:
            self.stats['errors'].append(f"Row {row_num}: Analysis error - {str(e)}")
    
    def _print_analysis_results(self):
        """Print comprehensive analysis results."""
        print("\n" + "="*60)
        print("PORTO DATASET ANALYSIS RESULTS")
        print("="*60)
        
        print(f"\nBasic Statistics:")
        print(f"  Total rows analyzed: {self.stats['total_rows']}")
        print(f"  Unique taxi IDs: {len(self.stats['taxi_ids'])}")
        print(f"  Errors encountered: {len(self.stats['errors'])}")
        
        print(f"\nCall Types:")
        for call_type, count in self.stats['call_types'].most_common():
            percentage = (count / self.stats['total_rows']) * 100
            print(f"  {call_type or 'EMPTY'}: {count} ({percentage:.1f}%)")
        
        print(f"\nDay Types:")
        for day_type, count in self.stats['day_types'].most_common():
            percentage = (count / self.stats['total_rows']) * 100
            print(f"  {day_type or 'EMPTY'}: {count} ({percentage:.1f}%)")
        
        print(f"\nMissing Data Flag:")
        for flag, count in self.stats['missing_data'].most_common():
            percentage = (count / self.stats['total_rows']) * 100
            print(f"  {flag or 'EMPTY'}: {count} ({percentage:.1f}%)")
        
        print(f"\nOrigin Stands (Top 10):")
        for stand, count in self.stats['origin_stands'].most_common(10):
            print(f"  Stand {stand}: {count} trips")
        
        print(f"\nPolyline Analysis:")
        print(f"  Empty polylines: {self.stats['empty_polylines']}")
        print(f"  Invalid polylines: {self.stats['invalid_polylines']}")
        
        if self.stats['coordinate_counts']:
            coord_counts = self.stats['coordinate_counts']
            print(f"  Coordinate points per trip:")
            print(f"    Min: {min(coord_counts)}")
            print(f"    Max: {max(coord_counts)}")
            print(f"    Average: {sum(coord_counts) / len(coord_counts):.1f}")
            print(f"    Median: {sorted(coord_counts)[len(coord_counts)//2]}")
        
        if self.stats['timestamps']:
            timestamps = self.stats['timestamps']
            min_ts = min(timestamps)
            max_ts = max(timestamps)
            print(f"\nTimestamp Range:")
            print(f"  Earliest: {datetime.fromtimestamp(min_ts)}")
            print(f"  Latest: {datetime.fromtimestamp(max_ts)}")
            print(f"  Duration: {(max_ts - min_ts) / (24*3600):.1f} days")
        
        if self.stats['errors']:
            print(f"\nFirst 10 Errors:")
            for error in self.stats['errors'][:10]:
                print(f"  {error}")
        
        print("\n" + "="*60)
    
    def generate_cleaning_recommendations(self):
        """Generate recommendations for data cleaning based on analysis."""
        print("\nDATA CLEANING RECOMMENDATIONS:")
        print("-" * 40)
        
        # Check for data quality issues
        if self.stats['invalid_polylines'] > 0:
            invalid_pct = (self.stats['invalid_polylines'] / self.stats['total_rows']) * 100
            print(f"• {invalid_pct:.1f}% of polylines are invalid JSON - implement robust parsing")
        
        if self.stats['empty_polylines'] > 0:
            empty_pct = (self.stats['empty_polylines'] / self.stats['total_rows']) * 100
            print(f"• {empty_pct:.1f}% of trips have no GPS coordinates - decide on handling strategy")
        
        # Check call types
        valid_call_types = {'A', 'B', 'C'}
        invalid_call_types = set(self.stats['call_types'].keys()) - valid_call_types
        if invalid_call_types:
            print(f"• Invalid call types found: {invalid_call_types} - implement validation")
        
        # Check day types
        valid_day_types = {'A', 'B', 'C'}
        invalid_day_types = set(self.stats['day_types'].keys()) - valid_day_types
        if invalid_day_types:
            print(f"• Invalid day types found: {invalid_day_types} - implement validation")
        
        # Coordinate analysis recommendations
        if self.stats['coordinate_counts']:
            avg_coords = sum(self.stats['coordinate_counts']) / len(self.stats['coordinate_counts'])
            if avg_coords > 100:
                print(f"• Average trip has {avg_coords:.0f} GPS points - consider position sampling for large trips")
        
        print("• Implement batch processing for large dataset")
        print("• Add geographic validation for Porto coordinates")
        print("• Use prepared statements to prevent SQL injection")
        print("• Implement transaction rollback on batch failures")


def main():
    """Main analysis function."""
    analyzer = PortoDataAnalyzer()
    
    print("Porto Dataset Analyzer")
    print("=" * 30)
    
    # Analyze sample of data
    analyzer.analyze_sample(10000)  # Analyze first 10k rows
    
    # Generate cleaning recommendations
    analyzer.generate_cleaning_recommendations()


if __name__ == "__main__":
    main()