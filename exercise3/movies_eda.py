#!/usr/bin/env python3
"""
Movies Dataset Exploratory Data Analysis (EDA)
This script performs comprehensive EDA on the Movies dataset to understand
data structure, quality, and prepare for MongoDB insertion.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
import ast
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# Set up plotting style
plt.style.use('default')
sns.set_palette("husl")

class MoviesEDA:
    def __init__(self, data_path='movies/'):
        self.data_path = data_path
        self.datasets = {}
        self.load_datasets()
    
    def load_datasets(self):
        """Load all CSV files and handle JSON-like strings in columns."""
        print("=" * 60)
        print("LOADING MOVIES DATASET")
        print("=" * 60)
        
        # Define files and their expected structures
        files = {
            'movies_metadata': 'movies_metadata.csv',
            'credits': 'credits.csv', 
            'keywords': 'keywords.csv',
            'ratings': 'ratings.csv',
            'ratings_small': 'ratings_small.csv',
            'links': 'links.csv',
            'links_small': 'links_small.csv'
        }
        
        for name, filename in files.items():
            try:
                df = pd.read_csv(f"{self.data_path}{filename}")
                self.datasets[name] = df
                print(f"✓ Loaded {name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
            except Exception as e:
                print(f"✗ Failed to load {filename}: {e}")
        
        print(f"\nTotal datasets loaded: {len(self.datasets)}")
    
    def basic_info(self):
        """Display basic information about each dataset."""
        print("\n" + "=" * 60)
        print("DATASET OVERVIEW")
        print("=" * 60)
        
        for name, df in self.datasets.items():
            print(f"\n📊 {name.upper()}")
            print("-" * 40)
            print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
            print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            print(f"Columns: {list(df.columns)}")
            
            # Check for duplicate rows
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                print(f"⚠️  Duplicate rows: {duplicates:,}")
            
            # Show data types
            print("\nData types:")
            for col, dtype in df.dtypes.items():
                null_count = df[col].isnull().sum()
                null_pct = (null_count / len(df)) * 100
                print(f"  {col}: {dtype} (nulls: {null_count:,}, {null_pct:.1f}%)")
    
    def analyze_movies_metadata(self):
        """Detailed analysis of the main movies metadata."""
        print("\n" + "=" * 60)
        print("MOVIES METADATA DETAILED ANALYSIS")
        print("=" * 60)
        
        df = self.datasets['movies_metadata'].copy()
        
        # Convert data types properly
        print(f"\n🔧 FIXING DATA TYPES")
        print("-" * 40)
        
        # Convert budget to numeric
        if 'budget' in df.columns:
            df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
            print(f"Budget converted to numeric. Non-numeric values: {df['budget'].isnull().sum()}")
        
        # Convert id to numeric
        if 'id' in df.columns:
            df['id'] = pd.to_numeric(df['id'], errors='coerce')
            print(f"ID converted to numeric. Non-numeric values: {df['id'].isnull().sum()}")
        
        # Convert popularity to numeric
        if 'popularity' in df.columns:
            df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce')
            print(f"Popularity converted to numeric. Non-numeric values: {df['popularity'].isnull().sum()}")
        
        # Basic statistics for numerical columns
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        print(f"\n📈 NUMERICAL COLUMNS ANALYSIS")
        print("-" * 40)
        print(df[numerical_cols].describe())
        
        # Analyze specific important columns
        print(f"\n🎬 MOVIE CHARACTERISTICS")
        print("-" * 40)
        
        # Release date analysis
        if 'release_date' in df.columns:
            df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
            print(f"Release date range: {df['release_date'].min()} to {df['release_date'].max()}")
            print(f"Movies with missing release dates: {df['release_date'].isnull().sum():,}")
        
        # Budget and revenue analysis
        if 'budget' in df.columns and 'revenue' in df.columns:
            valid_budget = df[df['budget'] > 0]
            valid_revenue = df[df['revenue'] > 0]
            print(f"Movies with valid budget data: {len(valid_budget):,}")
            print(f"Movies with valid revenue data: {len(valid_revenue):,}")
            
            if len(valid_budget) > 0:
                print(f"Budget range: ${valid_budget['budget'].min():,.0f} to ${valid_budget['budget'].max():,.0f}")
            if len(valid_revenue) > 0:
                print(f"Revenue range: ${valid_revenue['revenue'].min():,.0f} to ${valid_revenue['revenue'].max():,.0f}")
        
        # Rating analysis
        if 'vote_average' in df.columns:
            print(f"Rating range: {df['vote_average'].min():.1f} to {df['vote_average'].max():.1f}")
            print(f"Mean rating: {df['vote_average'].mean():.2f}")
        
        # Language analysis
        if 'original_language' in df.columns:
            lang_counts = df['original_language'].value_counts().head(10)
            print(f"\nTop 10 languages:")
            for lang, count in lang_counts.items():
                print(f"  {lang}: {count:,} movies")
        
        # Status analysis
        if 'status' in df.columns:
            status_counts = df['status'].value_counts()
            print(f"\nMovie status distribution:")
            for status, count in status_counts.items():
                print(f"  {status}: {count:,} movies")
        
        # Update the main dataset with cleaned data
        self.datasets['movies_metadata'] = df
    
    def analyze_json_columns(self):
        """Analyze columns containing JSON-like data."""
        print("\n" + "=" * 60)
        print("JSON COLUMNS ANALYSIS")
        print("=" * 60)
        
        df = self.datasets['movies_metadata']
        
        # Identify JSON-like columns
        json_columns = ['genres', 'production_companies', 'production_countries', 
                       'spoken_languages', 'belongs_to_collection']
        
        for col in json_columns:
            if col in df.columns:
                print(f"\n🔍 {col.upper()}")
                print("-" * 40)
                
                # Count non-null values
                non_null = df[col].notna().sum()
                print(f"Non-null entries: {non_null:,}")
                
                # Try to parse JSON and extract unique values
                try:
                    parsed_data = []
                    for item in df[col].dropna():
                        try:
                            if isinstance(item, str) and item.strip():
                                parsed = ast.literal_eval(item)
                                if isinstance(parsed, list):
                                    parsed_data.extend([x.get('name', x) if isinstance(x, dict) else x for x in parsed])
                                elif isinstance(parsed, dict):
                                    parsed_data.append(parsed.get('name', parsed))
                        except:
                            continue
                    
                    if parsed_data:
                        counter = Counter(parsed_data)
                        print(f"Unique values found: {len(counter)}")
                        print("Top 10 most common:")
                        for value, count in counter.most_common(10):
                            print(f"  {value}: {count}")
                
                except Exception as e:
                    print(f"Error parsing {col}: {e}")
    
    def analyze_ratings(self):
        """Analyze ratings datasets."""
        print("\n" + "=" * 60)
        print("RATINGS ANALYSIS")
        print("=" * 60)
        
        for dataset_name in ['ratings', 'ratings_small']:
            if dataset_name in self.datasets:
                df = self.datasets[dataset_name]
                print(f"\n⭐ {dataset_name.upper()}")
                print("-" * 40)
                
                # Basic stats
                print(f"Total ratings: {len(df):,}")
                print(f"Unique users: {df['userId'].nunique():,}")
                print(f"Unique movies: {df['movieId'].nunique():,}")
                print(f"Rating range: {df['rating'].min()} to {df['rating'].max()}")
                print(f"Average rating: {df['rating'].mean():.2f}")
                
                # Rating distribution
                rating_dist = df['rating'].value_counts().sort_index()
                print("\nRating distribution:")
                for rating, count in rating_dist.items():
                    pct = (count / len(df)) * 100
                    print(f"  {rating}: {count:,} ({pct:.1f}%)")
                
                # User activity analysis
                user_activity = df['userId'].value_counts()
                print(f"\nUser activity:")
                print(f"  Most active user: {user_activity.max()} ratings")
                print(f"  Average ratings per user: {user_activity.mean():.1f}")
                print(f"  Median ratings per user: {user_activity.median():.1f}")
                
                # Movie popularity analysis
                movie_popularity = df['movieId'].value_counts()
                print(f"\nMovie popularity:")
                print(f"  Most rated movie: {movie_popularity.max()} ratings")
                print(f"  Average ratings per movie: {movie_popularity.mean():.1f}")
                print(f"  Median ratings per movie: {movie_popularity.median():.1f}")
    
    def analyze_credits(self):
        """Analyze credits data."""
        print("\n" + "=" * 60)
        print("CREDITS ANALYSIS")
        print("=" * 60)
        
        if 'credits' not in self.datasets:
            print("Credits dataset not available")
            return
        
        df = self.datasets['credits']
        print(f"Movies with credit information: {len(df):,}")
        
        # Analyze cast data
        print(f"\n🎭 CAST ANALYSIS")
        print("-" * 40)
        
        cast_data = []
        for cast_str in df['cast'].dropna():
            try:
                cast_list = ast.literal_eval(cast_str)
                cast_data.extend([person.get('name', '') for person in cast_list if isinstance(person, dict)])
            except:
                continue
        
        if cast_data:
            cast_counter = Counter(cast_data)
            print(f"Unique actors/actresses: {len(cast_counter):,}")
            print("Top 10 most frequent cast members:")
            for name, count in cast_counter.most_common(10):
                print(f"  {name}: {count} movies")
        
        # Analyze crew data
        print(f"\n🎬 CREW ANALYSIS")
        print("-" * 40)
        
        crew_data = []
        for crew_str in df['crew'].dropna():
            try:
                crew_list = ast.literal_eval(crew_str)
                crew_data.extend([person.get('name', '') for person in crew_list if isinstance(person, dict)])
            except:
                continue
        
        if crew_data:
            crew_counter = Counter(crew_data)
            print(f"Unique crew members: {len(crew_counter):,}")
            print("Top 10 most frequent crew members:")
            for name, count in crew_counter.most_common(10):
                print(f"  {name}: {count} movies")
    
    def data_quality_assessment(self):
        """Assess data quality issues across all datasets."""
        print("\n" + "=" * 60)
        print("DATA QUALITY ASSESSMENT")
        print("=" * 60)
        
        for name, df in self.datasets.items():
            print(f"\n🔍 {name.upper()}")
            print("-" * 40)
            
            # Missing values analysis
            missing = df.isnull().sum()
            if missing.sum() > 0:
                print("Missing values:")
                for col, count in missing[missing > 0].items():
                    pct = (count / len(df)) * 100
                    print(f"  {col}: {count:,} ({pct:.1f}%)")
            else:
                print("✓ No missing values")
            
            # Duplicate analysis
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                print(f"⚠️  Duplicate rows: {duplicates:,}")
            else:
                print("✓ No duplicate rows")
            
            # Data type issues
            for col in df.columns:
                if df[col].dtype == 'object':
                    # Check for mixed types in object columns
                    sample = df[col].dropna().head(100)
                    types = set(type(x).__name__ for x in sample)
                    if len(types) > 1:
                        print(f"⚠️  Mixed types in {col}: {types}")
    
    def relationships_analysis(self):
        """Analyze relationships between datasets."""
        print("\n" + "=" * 60)
        print("DATASET RELATIONSHIPS ANALYSIS")
        print("=" * 60)
        
        # Check movie ID consistency across datasets
        movie_ids = {}
        
        # Get movie IDs from each dataset
        if 'movies_metadata' in self.datasets:
            movie_ids['movies_metadata'] = set(self.datasets['movies_metadata']['id'].dropna())
        
        if 'credits' in self.datasets:
            movie_ids['credits'] = set(self.datasets['credits']['id'].dropna())
        
        if 'keywords' in self.datasets:
            movie_ids['keywords'] = set(self.datasets['keywords']['id'].dropna())
        
        if 'links' in self.datasets:
            movie_ids['links'] = set(self.datasets['links']['tmdbId'].dropna())
        
        if 'ratings' in self.datasets:
            movie_ids['ratings'] = set(self.datasets['ratings']['movieId'].dropna())
        
        # Analyze overlaps
        print("Movie ID overlaps between datasets:")
        datasets = list(movie_ids.keys())
        for i, dataset1 in enumerate(datasets):
            for dataset2 in datasets[i+1:]:
                overlap = movie_ids[dataset1] & movie_ids[dataset2]
                total_unique = movie_ids[dataset1] | movie_ids[dataset2]
                overlap_pct = len(overlap) / len(total_unique) * 100 if total_unique else 0
                print(f"  {dataset1} ↔ {dataset2}: {len(overlap):,} common IDs ({overlap_pct:.1f}% overlap)")
    
    def create_visualizations(self):
        """Create visualizations for key insights."""
        print("\n" + "=" * 60)
        print("CREATING VISUALIZATIONS")
        print("=" * 60)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Movies Dataset - Key Insights', fontsize=16)
        
        # 1. Rating distribution (if ratings data exists)
        if 'ratings_small' in self.datasets:
            ax1 = axes[0, 0]
            rating_dist = self.datasets['ratings_small']['rating'].value_counts().sort_index()
            rating_dist.plot(kind='bar', ax=ax1)
            ax1.set_title('Rating Distribution')
            ax1.set_xlabel('Rating')
            ax1.set_ylabel('Count')
        
        # 2. Movies per year (if metadata exists)
        if 'movies_metadata' in self.datasets:
            ax2 = axes[0, 1]
            df = self.datasets['movies_metadata'].copy()
            df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
            df['year'] = df['release_date'].dt.year
            year_counts = df['year'].value_counts().sort_index()
            
            # Filter to reasonable year range
            year_counts = year_counts[(year_counts.index >= 1900) & (year_counts.index <= 2025)]
            
            year_counts.plot(ax=ax2)
            ax2.set_title('Movies Released per Year')
            ax2.set_xlabel('Year')
            ax2.set_ylabel('Number of Movies')
        
        # 3. Budget vs Revenue (if available)
        if 'movies_metadata' in self.datasets:
            ax3 = axes[1, 0]
            df = self.datasets['movies_metadata']
            valid_data = df[(df['budget'] > 0) & (df['revenue'] > 0)]
            
            if len(valid_data) > 0:
                ax3.scatter(valid_data['budget'], valid_data['revenue'], alpha=0.6)
                ax3.set_title('Budget vs Revenue')
                ax3.set_xlabel('Budget ($)')
                ax3.set_ylabel('Revenue ($)')
                ax3.set_xscale('log')
                ax3.set_yscale('log')
        
        # 4. Top genres (if available)
        if 'movies_metadata' in self.datasets:
            ax4 = axes[1, 1]
            df = self.datasets['movies_metadata']
            
            # Extract genre data
            genre_counts = {}
            for genres_str in df['genres'].dropna():
                try:
                    genres = ast.literal_eval(genres_str)
                    for genre in genres:
                        if isinstance(genre, dict) and 'name' in genre:
                            genre_name = genre['name']
                            genre_counts[genre_name] = genre_counts.get(genre_name, 0) + 1
                except:
                    continue
            
            if genre_counts:
                top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:10]
                genres, counts = zip(*top_genres)
                ax4.barh(genres, counts)
                ax4.set_title('Top 10 Genres')
                ax4.set_xlabel('Number of Movies')
        
        plt.tight_layout()
        plt.savefig('movies_eda_visualizations.png', dpi=300, bbox_inches='tight')
        print("✓ Visualizations saved to 'movies_eda_visualizations.png'")
        
        plt.show()
    
    def run_complete_eda(self):
        """Run the complete EDA process."""
        print("🎬 MOVIES DATASET - EXPLORATORY DATA ANALYSIS")
        print("=" * 60)
        
        self.basic_info()
        self.analyze_movies_metadata()
        self.analyze_json_columns()
        self.analyze_ratings()
        self.analyze_credits()
        self.data_quality_assessment()
        self.relationships_analysis()
        self.create_visualizations()
        
        print("\n" + "=" * 60)
        print("EDA COMPLETE")
        print("=" * 60)
        print("✓ All analyses completed successfully")
        print("✓ Visualizations generated")
        print("✓ Ready for data cleaning and MongoDB design")

def main():
    """Main function to run the EDA."""
    # Change to the exercise3 directory
    import os
    os.chdir('/Users/navn/Documents/Code/tdt4225-group110-exercises/exercise3')
    
    # Initialize and run EDA
    eda = MoviesEDA()
    eda.run_complete_eda()

if __name__ == "__main__":
    main()