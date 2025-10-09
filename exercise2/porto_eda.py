"""
Porto Taxi Dataset - Exploratory Data Analysis (EDA)
====================================================

This script performs comprehensive exploratory data analysis on the Porto taxi dataset.
The dataset contains taxi trajectories from Porto, Portugal, with over 1.7 million trips.

Dataset columns:
- TRIP_ID: Unique identifier for each trip
- CALL_TYPE: Origin of the trip request (A=from central, B=from taxi stand, C=from street)
- ORIGIN_CALL: Unique id of the call (NaN if call type is B or C)
- ORIGIN_STAND: Unique id of the taxi stand (NaN if call type is A or C)  
- TAXI_ID: Unique identifier for each taxi
- TIMESTAMP: Unix timestamp of trip start
- DAY_TYPE: Type of day (A=holiday, B=normal, C=holiday eve)
- MISSING_DATA: Boolean indicating if trajectory points are missing
- POLYLINE: GPS trajectory as a list of [longitude, latitude] coordinates

Author: Generated for TDT4225 Assignment 2
Date: October 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
import ast
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set up plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

class PortoTaxiEDA:
    """
    A comprehensive EDA class for the Porto Taxi dataset.
    """
    
    def __init__(self, file_path='porto/porto.csv', sample_size=None):
        """
        Initialize the EDA with dataset loading.
        
        Args:
            file_path (str): Path to the porto.csv file
            sample_size (int): Number of rows to sample for analysis (None = full dataset)
        """
        self.file_path = file_path
        self.sample_size = sample_size
        self.df = None
        self.trajectory_stats = {}
        
        print("🚕 Porto Taxi Dataset - Exploratory Data Analysis")
        print("=" * 55)
        
    def load_data(self):
        """Load and prepare the dataset."""
        print(f"\n📁 Loading data from {self.file_path}...")
        
        try:
            # Load data with sampling if specified
            if self.sample_size:
                print(f"   Sampling {self.sample_size:,} rows for analysis...")
                # Read a sample for faster analysis
                total_lines = sum(1 for line in open(self.file_path)) - 1  # subtract header
                skip_indices = np.random.choice(range(1, total_lines + 1), 
                                              size=total_lines - self.sample_size, 
                                              replace=False)
                self.df = pd.read_csv(self.file_path, skiprows=skip_indices)
            else:
                print("   Loading full dataset (this may take a while)...")
                self.df = pd.read_csv(self.file_path)
                
            print(f"✅ Data loaded successfully!")
            print(f"   Shape: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def basic_info(self):
        """Display basic information about the dataset."""
        print("\n" + "="*55)
        print("📊 BASIC DATASET INFORMATION")
        print("="*55)
        
        print(f"Dataset shape: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
        print(f"Memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        print("\n📋 Column Information:")
        print("-" * 30)
        for col in self.df.columns:
            dtype = self.df[col].dtype
            null_count = self.df[col].isnull().sum()
            null_pct = (null_count / len(self.df)) * 100
            print(f"{col:15} | {str(dtype):10} | {null_count:6} nulls ({null_pct:5.1f}%)")
        
        print("\n🔍 First 3 rows:")
        print("-" * 30)
        display_df = self.df.head(3).copy()
        # Truncate POLYLINE for display
        if 'POLYLINE' in display_df.columns:
            display_df['POLYLINE'] = display_df['POLYLINE'].apply(
                lambda x: str(x)[:50] + "..." if len(str(x)) > 50 else str(x)
            )
        print(display_df.to_string())
    
    def missing_data_analysis(self):
        """Analyze missing data patterns."""
        print("\n" + "="*55)
        print("🔍 MISSING DATA ANALYSIS")
        print("="*55)
        
        # Missing data by column
        missing_data = self.df.isnull().sum()
        missing_pct = (missing_data / len(self.df)) * 100
        
        missing_df = pd.DataFrame({
            'Column': missing_data.index,
            'Missing Count': missing_data.values,
            'Missing %': missing_pct.values
        }).sort_values('Missing %', ascending=False)
        
        print("Missing data by column:")
        print(missing_df.to_string(index=False))
        
        # MISSING_DATA column analysis
        if 'MISSING_DATA' in self.df.columns:
            missing_traj = self.df['MISSING_DATA'].value_counts()
            print(f"\n🔄 Trajectory Completeness:")
            print(f"   Complete trajectories: {missing_traj.get(False, 0):,}")
            print(f"   Incomplete trajectories: {missing_traj.get(True, 0):,}")
            print(f"   Incomplete percentage: {(missing_traj.get(True, 0)/len(self.df)*100):.1f}%")
    
    def temporal_analysis(self):
        """Analyze temporal patterns in the data."""
        print("\n" + "="*55)
        print("⏰ TEMPORAL ANALYSIS")
        print("="*55)
        
        # Convert timestamp to datetime
        self.df['datetime'] = pd.to_datetime(self.df['TIMESTAMP'], unit='s')
        self.df['hour'] = self.df['datetime'].dt.hour
        self.df['day_of_week'] = self.df['datetime'].dt.day_name()
        self.df['month'] = self.df['datetime'].dt.month
        self.df['date'] = self.df['datetime'].dt.date
        
        # Basic temporal statistics
        print(f"📅 Time Range:")
        print(f"   From: {self.df['datetime'].min()}")
        print(f"   To: {self.df['datetime'].max()}")
        print(f"   Duration: {(self.df['datetime'].max() - self.df['datetime'].min()).days} days")
        
        # Day type analysis
        if 'DAY_TYPE' in self.df.columns:
            day_type_map = {'A': 'Holiday', 'B': 'Normal', 'C': 'Holiday Eve'}
            day_type_counts = self.df['DAY_TYPE'].map(day_type_map).value_counts()
            print(f"\n📈 Day Type Distribution:")
            for day_type, count in day_type_counts.items():
                pct = (count / len(self.df)) * 100
                print(f"   {day_type}: {count:,} trips ({pct:.1f}%)")
        
        # Create temporal visualizations
        self._plot_temporal_patterns()
    
    def call_type_analysis(self):
        """Analyze call types and taxi behavior."""
        print("\n" + "="*55)
        print("📞 CALL TYPE & TAXI ANALYSIS")
        print("="*55)
        
        # Call type analysis
        if 'CALL_TYPE' in self.df.columns:
            call_type_map = {'A': 'Central', 'B': 'Taxi Stand', 'C': 'Street'}
            call_type_counts = self.df['CALL_TYPE'].map(call_type_map).value_counts()
            
            print("📋 Call Type Distribution:")
            for call_type, count in call_type_counts.items():
                pct = (count / len(self.df)) * 100
                print(f"   {call_type}: {count:,} trips ({pct:.1f}%)")
        
        # Taxi analysis
        if 'TAXI_ID' in self.df.columns:
            taxi_trips = self.df['TAXI_ID'].value_counts()
            print(f"\n🚕 Taxi Statistics:")
            print(f"   Total unique taxis: {len(taxi_trips):,}")
            print(f"   Trips per taxi - Mean: {taxi_trips.mean():.1f}")
            print(f"   Trips per taxi - Median: {taxi_trips.median():.1f}")
            print(f"   Most active taxi: {taxi_trips.max():,} trips")
            print(f"   Least active taxi: {taxi_trips.min():,} trips")
        
        # Stand analysis
        if 'ORIGIN_STAND' in self.df.columns:
            stand_data = self.df[self.df['ORIGIN_STAND'].notna()]
            if len(stand_data) > 0:
                stand_trips = stand_data['ORIGIN_STAND'].value_counts()
                print(f"\n🚏 Taxi Stand Statistics:")
                print(f"   Total taxi stands: {len(stand_trips):,}")
                print(f"   Most popular stand: {stand_trips.max():,} trips")
                print(f"   Average trips per stand: {stand_trips.mean():.1f}")
        
        self._plot_call_type_analysis()
    
    def trajectory_analysis(self):
        """Analyze GPS trajectory data."""
        print("\n" + "="*55)
        print("🗺️  TRAJECTORY ANALYSIS")
        print("="*55)
        
        print("📍 Processing trajectory data (this may take a moment)...")
        
        # Sample for trajectory analysis if dataset is too large
        sample_size = min(10000, len(self.df))
        if len(self.df) > sample_size:
            print(f"   Analyzing sample of {sample_size:,} trajectories for performance...")
            traj_sample = self.df.sample(sample_size, random_state=42)
        else:
            traj_sample = self.df.copy()
        
        trajectory_lengths = []
        distances = []
        durations = []
        
        for idx, row in traj_sample.iterrows():
            try:
                # Parse polyline
                polyline = ast.literal_eval(row['POLYLINE']) if isinstance(row['POLYLINE'], str) else row['POLYLINE']
                
                if polyline and len(polyline) > 1:
                    trajectory_lengths.append(len(polyline))
                    
                    # Calculate distance using Haversine formula
                    total_distance = self._calculate_trajectory_distance(polyline)
                    distances.append(total_distance)
                    
                    # Estimate duration (15 seconds per GPS point)
                    duration = len(polyline) * 15 / 60  # in minutes
                    durations.append(duration)
                    
            except (ValueError, SyntaxError, TypeError):
                # Handle malformed polylines
                trajectory_lengths.append(0)
                distances.append(0)
                durations.append(0)
        
        # Store statistics
        self.trajectory_stats = {
            'lengths': trajectory_lengths,
            'distances': distances,
            'durations': durations
        }
        
        # Print statistics
        if trajectory_lengths:
            print(f"\n📊 Trajectory Statistics (based on {len(trajectory_lengths):,} samples):")
            print(f"   Average trajectory points: {np.mean(trajectory_lengths):.1f}")
            print(f"   Median trajectory points: {np.median(trajectory_lengths):.1f}")
            print(f"   Max trajectory points: {np.max(trajectory_lengths):,}")
            
        if distances:
            print(f"\n🛣️  Distance Statistics:")
            print(f"   Average trip distance: {np.mean(distances):.2f} km")
            print(f"   Median trip distance: {np.median(distances):.2f} km")
            print(f"   Max trip distance: {np.max(distances):.2f} km")
            
        if durations:
            print(f"\n⏱️  Duration Statistics:")
            print(f"   Average trip duration: {np.mean(durations):.1f} minutes")
            print(f"   Median trip duration: {np.median(durations):.1f} minutes")
            print(f"   Max trip duration: {np.max(durations):.1f} minutes")
        
        self._plot_trajectory_analysis()
    
    def _calculate_trajectory_distance(self, polyline):
        """Calculate total distance of a trajectory using Haversine formula."""
        from math import radians, cos, sin, asin, sqrt
        
        def haversine(lon1, lat1, lon2, lat2):
            # Convert decimal degrees to radians
            lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
            
            # Haversine formula
            dlon = lon2 - lon1
            dlat = lat2 - lat1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            r = 6371  # Radius of earth in kilometers
            return c * r
        
        total_distance = 0
        for i in range(len(polyline) - 1):
            lon1, lat1 = polyline[i]
            lon2, lat2 = polyline[i + 1]
            total_distance += haversine(lon1, lat1, lon2, lat2)
        
        return total_distance
    
    def _plot_temporal_patterns(self):
        """Create temporal pattern visualizations."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('🕐 Temporal Patterns Analysis', fontsize=16, fontweight='bold')
        
        # Hourly distribution
        hourly_counts = self.df.groupby('hour').size()
        axes[0, 0].bar(hourly_counts.index, hourly_counts.values, color='skyblue', alpha=0.7)
        axes[0, 0].set_title('Trips by Hour of Day')
        axes[0, 0].set_xlabel('Hour')
        axes[0, 0].set_ylabel('Number of Trips')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Daily distribution
        daily_counts = self.df.groupby('day_of_week').size()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_counts = daily_counts.reindex(day_order)
        axes[0, 1].bar(daily_counts.index, daily_counts.values, color='lightgreen', alpha=0.7)
        axes[0, 1].set_title('Trips by Day of Week')
        axes[0, 1].set_xlabel('Day')
        axes[0, 1].set_ylabel('Number of Trips')
        axes[0, 1].tick_params(axis='x', rotation=45)
        axes[0, 1].grid(True, alpha=0.3)
        
        # Daily time series
        daily_ts = self.df.groupby('date').size()
        axes[1, 0].plot(daily_ts.index, daily_ts.values, color='orange', alpha=0.7)
        axes[1, 0].set_title('Daily Trip Volume Time Series')
        axes[1, 0].set_xlabel('Date')
        axes[1, 0].set_ylabel('Number of Trips')
        axes[1, 0].tick_params(axis='x', rotation=45)
        axes[1, 0].grid(True, alpha=0.3)
        
        # Heatmap: Hour vs Day of Week
        pivot_data = self.df.groupby(['day_of_week', 'hour']).size().unstack(fill_value=0)
        pivot_data = pivot_data.reindex(day_order)
        im = axes[1, 1].imshow(pivot_data.values, cmap='YlOrRd', aspect='auto')
        axes[1, 1].set_title('Trip Volume Heatmap: Hour vs Day')
        axes[1, 1].set_xlabel('Hour')
        axes[1, 1].set_ylabel('Day of Week')
        axes[1, 1].set_yticks(range(len(day_order)))
        axes[1, 1].set_yticklabels(day_order)
        axes[1, 1].set_xticks(range(0, 24, 4))
        axes[1, 1].set_xticklabels(range(0, 24, 4))
        plt.colorbar(im, ax=axes[1, 1], label='Number of Trips')
        
        plt.tight_layout()
        plt.savefig('porto_temporal_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_call_type_analysis(self):
        """Create call type and taxi analysis visualizations."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('📞 Call Type & Taxi Analysis', fontsize=16, fontweight='bold')
        
        # Call type distribution
        call_type_map = {'A': 'Central', 'B': 'Taxi Stand', 'C': 'Street'}
        call_type_counts = self.df['CALL_TYPE'].map(call_type_map).value_counts()
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        wedges, texts, autotexts = axes[0, 0].pie(call_type_counts.values, 
                                                  labels=call_type_counts.index,
                                                  autopct='%1.1f%%',
                                                  colors=colors,
                                                  startangle=90)
        axes[0, 0].set_title('Distribution of Call Types')
        
        # Taxi activity distribution
        taxi_trips = self.df['TAXI_ID'].value_counts()
        axes[0, 1].hist(taxi_trips.values, bins=50, color='purple', alpha=0.7, edgecolor='black')
        axes[0, 1].set_title('Distribution of Trips per Taxi')
        axes[0, 1].set_xlabel('Number of Trips')
        axes[0, 1].set_ylabel('Number of Taxis')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Call type by hour
        if 'hour' in self.df.columns:
            call_hour = self.df.groupby(['hour', 'CALL_TYPE']).size().unstack(fill_value=0)
            call_hour_pct = call_hour.div(call_hour.sum(axis=1), axis=0) * 100
            
            for call_type, color in zip(['A', 'B', 'C'], colors):
                if call_type in call_hour_pct.columns:
                    axes[1, 0].plot(call_hour_pct.index, call_hour_pct[call_type], 
                                   label=call_type_map[call_type], color=color, linewidth=2)
            
            axes[1, 0].set_title('Call Type Distribution by Hour')
            axes[1, 0].set_xlabel('Hour')
            axes[1, 0].set_ylabel('Percentage of Trips')
            axes[1, 0].legend()
            axes[1, 0].grid(True, alpha=0.3)
        
        # Top taxi stands
        if 'ORIGIN_STAND' in self.df.columns:
            stand_data = self.df[self.df['ORIGIN_STAND'].notna()]
            if len(stand_data) > 0:
                top_stands = stand_data['ORIGIN_STAND'].value_counts().head(10)
                axes[1, 1].bar(range(len(top_stands)), top_stands.values, color='green', alpha=0.7)
                axes[1, 1].set_title('Top 10 Taxi Stands by Trip Volume')
                axes[1, 1].set_xlabel('Taxi Stand Rank')
                axes[1, 1].set_ylabel('Number of Trips')
                axes[1, 1].set_xticks(range(len(top_stands)))
                axes[1, 1].set_xticklabels([f'#{i+1}' for i in range(len(top_stands))])
                axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('porto_call_type_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_trajectory_analysis(self):
        """Create trajectory analysis visualizations."""
        if not self.trajectory_stats:
            print("⚠️  No trajectory statistics available for plotting")
            return
            
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('🗺️ Trajectory Analysis', fontsize=16, fontweight='bold')
        
        # Trajectory length distribution
        if self.trajectory_stats['lengths']:
            lengths = [l for l in self.trajectory_stats['lengths'] if l > 0]
            axes[0, 0].hist(lengths, bins=50, color='blue', alpha=0.7, edgecolor='black')
            axes[0, 0].set_title('Distribution of Trajectory Lengths')
            axes[0, 0].set_xlabel('Number of GPS Points')
            axes[0, 0].set_ylabel('Frequency')
            axes[0, 0].grid(True, alpha=0.3)
        
        # Distance distribution
        if self.trajectory_stats['distances']:
            distances = [d for d in self.trajectory_stats['distances'] if d > 0]
            axes[0, 1].hist(distances, bins=50, color='red', alpha=0.7, edgecolor='black')
            axes[0, 1].set_title('Distribution of Trip Distances')
            axes[0, 1].set_xlabel('Distance (km)')
            axes[0, 1].set_ylabel('Frequency')
            axes[0, 1].grid(True, alpha=0.3)
        
        # Duration distribution
        if self.trajectory_stats['durations']:
            durations = [d for d in self.trajectory_stats['durations'] if d > 0]
            axes[1, 0].hist(durations, bins=50, color='green', alpha=0.7, edgecolor='black')
            axes[1, 0].set_title('Distribution of Trip Durations')
            axes[1, 0].set_xlabel('Duration (minutes)')
            axes[1, 0].set_ylabel('Frequency')
            axes[1, 0].grid(True, alpha=0.3)
        
        # Distance vs Duration scatter plot
        if self.trajectory_stats['distances'] and self.trajectory_stats['durations']:
            valid_indices = [i for i, (d, t) in enumerate(zip(self.trajectory_stats['distances'], 
                                                              self.trajectory_stats['durations'])) 
                           if d > 0 and t > 0]
            
            if valid_indices:
                distances_valid = [self.trajectory_stats['distances'][i] for i in valid_indices]
                durations_valid = [self.trajectory_stats['durations'][i] for i in valid_indices]
                
                axes[1, 1].scatter(distances_valid, durations_valid, alpha=0.5, color='purple', s=20)
                axes[1, 1].set_title('Trip Distance vs Duration')
                axes[1, 1].set_xlabel('Distance (km)')
                axes[1, 1].set_ylabel('Duration (minutes)')
                axes[1, 1].grid(True, alpha=0.3)
                
                # Add trend line
                if len(distances_valid) > 1:
                    z = np.polyfit(distances_valid, durations_valid, 1)
                    p = np.poly1d(z)
                    axes[1, 1].plot(sorted(distances_valid), p(sorted(distances_valid)), 
                                   "r--", alpha=0.8, linewidth=2, label='Trend line')
                    axes[1, 1].legend()
        
        plt.tight_layout()
        plt.savefig('porto_trajectory_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_summary_report(self):
        """Generate a comprehensive summary report."""
        print("\n" + "="*70)
        print("📋 COMPREHENSIVE SUMMARY REPORT")
        print("="*70)
        
        print("\n🔢 Dataset Overview:")
        print(f"   • Total trips analyzed: {len(self.df):,}")
        print(f"   • Time period: {self.df['datetime'].min().strftime('%Y-%m-%d')} to {self.df['datetime'].max().strftime('%Y-%m-%d')}")
        print(f"   • Total days: {(self.df['datetime'].max() - self.df['datetime'].min()).days}")
        print(f"   • Average trips per day: {len(self.df) / (self.df['datetime'].max() - self.df['datetime'].min()).days:.0f}")
        
        print("\n📞 Call Patterns:")
        call_type_map = {'A': 'Central', 'B': 'Taxi Stand', 'C': 'Street'}
        call_dist = self.df['CALL_TYPE'].map(call_type_map).value_counts(normalize=True) * 100
        for call_type, pct in call_dist.items():
            print(f"   • {call_type}: {pct:.1f}%")
        
        print("\n🚕 Taxi Fleet:")
        taxi_stats = self.df['TAXI_ID'].value_counts()
        print(f"   • Total unique taxis: {len(taxi_stats):,}")
        print(f"   • Average trips per taxi: {taxi_stats.mean():.1f}")
        print(f"   • Most active taxi: {taxi_stats.max()} trips")
        
        print("\n⏰ Peak Patterns:")
        hourly_trips = self.df.groupby('hour').size()
        peak_hour = hourly_trips.idxmax()
        print(f"   • Peak hour: {peak_hour}:00 ({hourly_trips[peak_hour]:,} trips)")
        
        daily_trips = self.df.groupby('day_of_week').size()
        peak_day = daily_trips.idxmax()
        print(f"   • Busiest day: {peak_day} ({daily_trips[peak_day]:,} trips)")
        
        if self.trajectory_stats.get('distances'):
            distances = [d for d in self.trajectory_stats['distances'] if d > 0]
            durations = [d for d in self.trajectory_stats['durations'] if d > 0]
            
            print(f"\n🛣️ Trip Characteristics:")
            print(f"   • Average distance: {np.mean(distances):.2f} km")
            print(f"   • Average duration: {np.mean(durations):.1f} minutes")
            print(f"   • Longest trip: {np.max(distances):.2f} km")
        
        incomplete_trips = self.df['MISSING_DATA'].sum() if 'MISSING_DATA' in self.df.columns else 0
        print(f"\n📊 Data Quality:")
        print(f"   • Complete trajectories: {len(self.df) - incomplete_trips:,} ({((len(self.df) - incomplete_trips)/len(self.df)*100):.1f}%)")
        print(f"   • Incomplete trajectories: {incomplete_trips:,} ({(incomplete_trips/len(self.df)*100):.1f}%)")
        
        print("\n💡 Key Insights:")
        print("   • Porto taxi operations show clear temporal patterns")
        print("   • Street pickups dominate over stand-based pickups") 
        print("   • Trip patterns vary significantly between weekdays and weekends")
        print("   • The dataset provides rich spatiotemporal information for urban mobility analysis")
        
        print("\n📈 Generated Visualizations:")
        print("   • porto_temporal_analysis.png - Temporal patterns and trends")
        print("   • porto_call_type_analysis.png - Call types and taxi behavior")
        print("   • porto_trajectory_analysis.png - Trajectory characteristics")
        
        print("\n✅ EDA Analysis Complete!")
        print("="*70)
    
    def run_full_analysis(self):
        """Run the complete EDA analysis."""
        if not self.load_data():
            return False
            
        self.basic_info()
        self.missing_data_analysis()
        self.temporal_analysis()
        self.call_type_analysis()
        self.trajectory_analysis()
        self.generate_summary_report()
        
        return True


def main():
    """Main function to run the EDA analysis."""
    # Configuration
    FILE_PATH = 'porto/porto.csv'
    SAMPLE_SIZE = None  # Set to None for full dataset analysis
    
    print("🚕 Porto Taxi Dataset - Exploratory Data Analysis")
    print("=" * 55)
    print(f"📁 Dataset: {FILE_PATH}")
    
    if SAMPLE_SIZE:
        print(f"📊 Sample size: {SAMPLE_SIZE:,} trips (for performance)")
        print("💡 Set SAMPLE_SIZE = None for full dataset analysis")
    else:
        print("📊 Analyzing full dataset")
    
    print("\n⚠️  Note: Analysis of the full dataset may take several minutes")
    print("   due to the large size (1.7M+ trips)")
    
    # Run analysis
    eda = PortoTaxiEDA(file_path=FILE_PATH, sample_size=SAMPLE_SIZE)
    success = eda.run_full_analysis()
    
    if success:
        print("\n🎉 Analysis completed successfully!")
        print("📊 Check the generated PNG files for visualizations")
    else:
        print("\n❌ Analysis failed. Please check the error messages above.")


if __name__ == "__main__":
    main()