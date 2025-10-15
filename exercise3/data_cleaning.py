#!/usr/bin/env python3
"""
Movies Dataset Data Cleaning and MongoDB Preparation
This script cleans the data based on EDA findings and prepares it for MongoDB insertion.
"""

import pandas as pd
import numpy as np
import json
import ast
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class MoviesDataCleaner:
    def __init__(self, data_path='movies/'):
        self.data_path = data_path
        self.datasets = {}
        self.cleaned_datasets = {}
        self.load_datasets()
    
    def load_datasets(self):
        """Load all CSV files."""
        print("=" * 60)
        print("LOADING DATASETS FOR CLEANING")
        print("=" * 60)
        
        files = {
            'movies_metadata': 'movies_metadata.csv',
            'credits': 'credits.csv', 
            'keywords': 'keywords.csv',
            'ratings_small': 'ratings_small.csv',  # Using small version for demo
            'links_small': 'links_small.csv'       # Using small version for demo
        }
        
        for name, filename in files.items():
            try:
                df = pd.read_csv(f"{self.data_path}{filename}")
                self.datasets[name] = df
                print(f"✓ Loaded {name}: {df.shape[0]:,} rows × {df.shape[1]} columns")
            except Exception as e:
                print(f"✗ Failed to load {filename}: {e}")
    
    def clean_movies_metadata(self):
        """Clean the main movies metadata dataset."""
        print(f"\n📽️ CLEANING MOVIES METADATA")
        print("-" * 40)
        
        df = self.datasets['movies_metadata'].copy()
        
        # Fix data types
        df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
        df['id'] = pd.to_numeric(df['id'], errors='coerce')
        df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce')
        df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
        
        # Remove rows with invalid IDs (can't be linked to other datasets)
        original_count = len(df)
        df = df[df['id'].notna()]
        print(f"Removed {original_count - len(df)} rows with invalid IDs")
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['id'])
        print(f"Removed duplicates, final count: {len(df)}")
        
        # Extract year from release date
        df['release_year'] = df['release_date'].dt.year
        
        # Clean and structure JSON fields
        df['genres_list'] = df['genres'].apply(self._parse_json_list)
        df['production_companies_list'] = df['production_companies'].apply(self._parse_json_list)
        df['production_countries_list'] = df['production_countries'].apply(self._parse_json_list)
        df['spoken_languages_list'] = df['spoken_languages'].apply(self._parse_json_list)
        df['belongs_to_collection_dict'] = df['belongs_to_collection'].apply(self._parse_json_dict)
        
        # Convert boolean fields
        df['adult'] = df['adult'].map({'True': True, 'False': False})
        df['video'] = df['video'].map({'True': True, 'False': False})
        
        # Fill missing values with appropriate defaults
        df['budget'] = df['budget'].fillna(0)
        df['revenue'] = df['revenue'].fillna(0)
        df['runtime'] = df['runtime'].fillna(0)
        df['vote_average'] = df['vote_average'].fillna(0)
        df['vote_count'] = df['vote_count'].fillna(0)
        df['popularity'] = df['popularity'].fillna(0)
        
        # Clean text fields
        df['overview'] = df['overview'].fillna('')
        df['tagline'] = df['tagline'].fillna('')
        df['homepage'] = df['homepage'].fillna('')
        df['poster_path'] = df['poster_path'].fillna('')
        df['imdb_id'] = df['imdb_id'].fillna('')
        df['original_language'] = df['original_language'].fillna('unknown')
        df['status'] = df['status'].fillna('Unknown')
        
        # Select and rename columns for MongoDB
        clean_columns = [
            'id', 'title', 'original_title', 'overview', 'tagline', 'release_date', 'release_year',
            'runtime', 'budget', 'revenue', 'vote_average', 'vote_count', 'popularity',
            'adult', 'video', 'status', 'homepage', 'poster_path', 'imdb_id', 'original_language',
            'genres_list', 'production_companies_list', 'production_countries_list', 
            'spoken_languages_list', 'belongs_to_collection_dict'
        ]
        
        df_clean = df[clean_columns].copy()
        df_clean = df_clean.rename(columns={'id': 'movie_id'})
        
        self.cleaned_datasets['movies'] = df_clean
        print(f"✓ Cleaned movies metadata: {len(df_clean)} records")
        
        return df_clean
    
    def clean_credits(self):
        """Clean and structure credits data."""
        print(f"\n🎭 CLEANING CREDITS DATA")
        print("-" * 40)
        
        df = self.datasets['credits'].copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['id'])
        
        # Parse cast and crew JSON data
        df['cast_list'] = df['cast'].apply(self._parse_cast_crew)
        df['crew_list'] = df['crew'].apply(self._parse_cast_crew)
        
        # Select relevant columns
        df_clean = df[['id', 'cast_list', 'crew_list']].copy()
        df_clean = df_clean.rename(columns={'id': 'movie_id'})
        
        # Only keep records that have movie metadata
        if 'movies' in self.cleaned_datasets:
            valid_movie_ids = set(self.cleaned_datasets['movies']['movie_id'])
            df_clean = df_clean[df_clean['movie_id'].isin(valid_movie_ids)]
        
        self.cleaned_datasets['credits'] = df_clean
        print(f"✓ Cleaned credits: {len(df_clean)} records")
        
        return df_clean
    
    def clean_keywords(self):
        """Clean keywords data."""
        print(f"\n🔑 CLEANING KEYWORDS DATA")
        print("-" * 40)
        
        df = self.datasets['keywords'].copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['id'])
        
        # Parse keywords JSON
        df['keywords_list'] = df['keywords'].apply(self._parse_json_list)
        
        # Select relevant columns
        df_clean = df[['id', 'keywords_list']].copy()
        df_clean = df_clean.rename(columns={'id': 'movie_id'})
        
        # Only keep records that have movie metadata
        if 'movies' in self.cleaned_datasets:
            valid_movie_ids = set(self.cleaned_datasets['movies']['movie_id'])
            df_clean = df_clean[df_clean['movie_id'].isin(valid_movie_ids)]
        
        self.cleaned_datasets['keywords'] = df_clean
        print(f"✓ Cleaned keywords: {len(df_clean)} records")
        
        return df_clean
    
    def clean_ratings(self):
        """Clean ratings data."""
        print(f"\n⭐ CLEANING RATINGS DATA")
        print("-" * 40)
        
        df = self.datasets['ratings_small'].copy()
        
        # Convert timestamp to datetime
        df['rated_at'] = pd.to_datetime(df['timestamp'], unit='s')
        df['rated_year'] = df['rated_at'].dt.year
        df['rated_month'] = df['rated_at'].dt.month
        
        # Select relevant columns
        df_clean = df[['userId', 'movieId', 'rating', 'rated_at', 'rated_year', 'rated_month']].copy()
        df_clean = df_clean.rename(columns={
            'userId': 'user_id',
            'movieId': 'movie_id',
            'rated_at': 'timestamp'
        })
        
        self.cleaned_datasets['ratings'] = df_clean
        print(f"✓ Cleaned ratings: {len(df_clean)} records")
        
        return df_clean
    
    def clean_links(self):
        """Clean links data."""
        print(f"\n🔗 CLEANING LINKS DATA")
        print("-" * 40)
        
        df = self.datasets['links_small'].copy()
        
        # Handle missing tmdbId
        df['tmdbId'] = df['tmdbId'].fillna(0).astype(int)
        
        # Select relevant columns
        df_clean = df[['movieId', 'imdbId', 'tmdbId']].copy()
        df_clean = df_clean.rename(columns={
            'movieId': 'movielens_id',
            'imdbId': 'imdb_id',
            'tmdbId': 'tmdb_id'
        })
        
        self.cleaned_datasets['links'] = df_clean
        print(f"✓ Cleaned links: {len(df_clean)} records")
        
        return df_clean
    
    def _parse_json_list(self, json_str):
        """Parse JSON string containing a list of dictionaries and extract 'name' fields."""
        if pd.isna(json_str) or json_str == '' or json_str == '[]':
            return []
        
        try:
            parsed = ast.literal_eval(json_str)
            if isinstance(parsed, list):
                return [item.get('name', item) if isinstance(item, dict) else item for item in parsed]
            return []
        except:
            return []
    
    def _parse_json_dict(self, json_str):
        """Parse JSON string containing a dictionary."""
        if pd.isna(json_str) or json_str == '':
            return None
        
        try:
            parsed = ast.literal_eval(json_str)
            if isinstance(parsed, dict):
                return parsed
            return None
        except:
            return None
    
    def _parse_cast_crew(self, json_str):
        """Parse cast or crew JSON data."""
        if pd.isna(json_str) or json_str == '':
            return []
        
        try:
            parsed = ast.literal_eval(json_str)
            if isinstance(parsed, list):
                # Keep relevant fields for cast/crew
                result = []
                for person in parsed:
                    if isinstance(person, dict):
                        clean_person = {
                            'id': person.get('id'),
                            'name': person.get('name'),
                            'gender': person.get('gender'),
                            'profile_path': person.get('profile_path')
                        }
                        
                        # Additional fields for cast
                        if 'character' in person:
                            clean_person['character'] = person.get('character')
                            clean_person['order'] = person.get('order', 999)
                        
                        # Additional fields for crew
                        if 'job' in person:
                            clean_person['job'] = person.get('job')
                            clean_person['department'] = person.get('department')
                        
                        result.append(clean_person)
                
                return result
            return []
        except:
            return []
    
    def create_aggregated_collections(self):
        """Create aggregated collections for MongoDB."""
        print(f"\n🎬 CREATING AGGREGATED COLLECTIONS")
        print("-" * 40)
        
        # Create complete movies collection with all related data
        movies_complete = self.cleaned_datasets['movies'].copy()
        
        # Add credits data
        if 'credits' in self.cleaned_datasets:
            credits_dict = self.cleaned_datasets['credits'].set_index('movie_id').to_dict('index')
            movies_complete['cast'] = movies_complete['movie_id'].map(
                lambda x: credits_dict.get(x, {}).get('cast_list', [])
            )
            movies_complete['crew'] = movies_complete['movie_id'].map(
                lambda x: credits_dict.get(x, {}).get('crew_list', [])
            )
        else:
            movies_complete['cast'] = [[]] * len(movies_complete)
            movies_complete['crew'] = [[]] * len(movies_complete)
        
        # Add keywords data
        if 'keywords' in self.cleaned_datasets:
            keywords_dict = self.cleaned_datasets['keywords'].set_index('movie_id').to_dict('index')
            movies_complete['keywords'] = movies_complete['movie_id'].map(
                lambda x: keywords_dict.get(x, {}).get('keywords_list', [])
            )
        else:
            movies_complete['keywords'] = [[]] * len(movies_complete)
        
        self.cleaned_datasets['movies_complete'] = movies_complete
        print(f"✓ Created complete movies collection: {len(movies_complete)} records")
        
        # Create user profiles from ratings
        if 'ratings' in self.cleaned_datasets:
            ratings = self.cleaned_datasets['ratings']
            
            user_profiles = ratings.groupby('user_id').agg({
                'rating': ['count', 'mean', 'std'],
                'movie_id': lambda x: list(x),
                'timestamp': ['min', 'max']
            }).round(2)
            
            user_profiles.columns = [
                'total_ratings', 'avg_rating', 'rating_std',
                'rated_movies', 'first_rating', 'last_rating'
            ]
            
            user_profiles = user_profiles.reset_index()
            user_profiles['rating_std'] = user_profiles['rating_std'].fillna(0)
            
            self.cleaned_datasets['user_profiles'] = user_profiles
            print(f"✓ Created user profiles: {len(user_profiles)} users")
        
        # Create movie statistics from ratings
        if 'ratings' in self.cleaned_datasets:
            ratings = self.cleaned_datasets['ratings']
            
            movie_stats = ratings.groupby('movie_id').agg({
                'rating': ['count', 'mean', 'std'],
                'user_id': lambda x: list(x),
                'timestamp': ['min', 'max']
            }).round(2)
            
            movie_stats.columns = [
                'rating_count', 'avg_rating', 'rating_std',
                'raters', 'first_rating', 'last_rating'
            ]
            
            movie_stats = movie_stats.reset_index()
            movie_stats['rating_std'] = movie_stats['rating_std'].fillna(0)
            
            self.cleaned_datasets['movie_statistics'] = movie_stats
            print(f"✓ Created movie statistics: {len(movie_stats)} movies")
    
    def prepare_for_mongodb(self):
        """Convert all datasets to MongoDB-ready format."""
        print(f"\n🗃️ PREPARING FOR MONGODB")
        print("-" * 40)
        
        mongodb_ready = {}
        
        for collection_name, df in self.cleaned_datasets.items():
            # Convert DataFrame to list of dictionaries
            records = df.to_dict('records')
            
            # Convert numpy types to native Python types
            for record in records:
                for key, value in record.items():
                    if value is None:
                        record[key] = None
                    elif isinstance(value, (list, dict)):
                        record[key] = value  # Keep lists and dicts as-is
                    elif pd.isna(value) if not isinstance(value, (list, dict)) else False:
                        record[key] = None
                    elif isinstance(value, (np.integer, np.int64)):
                        record[key] = int(value)
                    elif isinstance(value, (np.floating, np.float64)):
                        record[key] = float(value)
                    elif isinstance(value, np.bool_):
                        record[key] = bool(value)
                    elif isinstance(value, pd.Timestamp):
                        record[key] = value.to_pydatetime()
            
            mongodb_ready[collection_name] = records
            print(f"✓ Prepared {collection_name}: {len(records)} documents")
        
        return mongodb_ready
    
    def run_cleaning_pipeline(self):
        """Run the complete data cleaning pipeline."""
        print("🧹 MOVIES DATASET - DATA CLEANING PIPELINE")
        print("=" * 60)
        
        # Clean individual datasets
        self.clean_movies_metadata()
        self.clean_credits()
        self.clean_keywords()
        self.clean_ratings()
        self.clean_links()
        
        # Create aggregated collections
        self.create_aggregated_collections()
        
        # Prepare for MongoDB
        mongodb_data = self.prepare_for_mongodb()
        
        print(f"\n" + "=" * 60)
        print("DATA CLEANING COMPLETE")
        print("=" * 60)
        print("✓ All datasets cleaned and prepared")
        print("✓ Aggregated collections created")
        print("✓ Data ready for MongoDB insertion")
        
        # Show final statistics
        print(f"\n📊 FINAL DATASET STATISTICS")
        print("-" * 40)
        for collection_name, data in mongodb_data.items():
            print(f"{collection_name}: {len(data):,} documents")
        
        return mongodb_data

def main():
    """Main function to run the data cleaning pipeline."""
    import os
    os.chdir('/Users/navn/Documents/Code/tdt4225-group110-exercises/exercise3')
    
    # Initialize and run cleaning
    cleaner = MoviesDataCleaner()
    cleaned_data = cleaner.run_cleaning_pipeline()
    
    # Save cleaned data to JSON files for inspection
    for collection_name, data in cleaned_data.items():
        with open(f'cleaned_{collection_name}.json', 'w') as f:
            json.dump(data[:5], f, indent=2, default=str)  # Save first 5 records as examples
        print(f"✓ Saved sample of {collection_name} to cleaned_{collection_name}.json")

if __name__ == "__main__":
    main()