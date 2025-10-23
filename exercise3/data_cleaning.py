#!/usr/bin/env python3
"""
Movies Dataset Data Cleaning and MongoDB Preparation
This script cleans the data and prepares it for MongoDB insertion.
"""

import pandas as pd
import numpy as np
import json
import ast
import warnings
from pymongo import errors
from DbConnector import DbConnector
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
            'ratings': 'ratings_small.csv',
            'links': 'links_small.csv' 
        }
        
        for name, filename in files.items():
            try:
                df = pd.read_csv(f"{self.data_path}{filename}")
                self.datasets[name] = df
                print(f"✓ Loaded {name}.csv")
            except Exception as e:
                print(f"✗ Failed to load {filename}: {e}")
        print("=" * 60)
    
    def clean_movies_metadata(self):
        """Clean the main movies metadata dataset."""
        print(f"\nCLEANING MOVIES METADATA...")
        
        df = self.datasets['movies_metadata'].copy()
        
        # Convert columns to appropriate types
        df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
        df['id'] = pd.to_numeric(df['id'], errors='coerce')
        df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce')
        df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
        
        # Remove rows with invalid IDs
        original_count = len(df)
        df = df[df['id'].notna()]
        print(f"Removed {original_count - len(df)} rows with invalid IDs")
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['id'])
        print(f"Removed duplicates, final count: {len(df)}")
    
        # Extract year from release_date for easier querying
        df['year'] = df['release_date'].dt.year
    
        # Clean and structure JSON fields
        df['genres_list'] = df['genres'].apply(self._parse_json_list)
        df['production_companies_list'] = df['production_companies'].apply(self._parse_json_list)
        df['production_countries_list'] = df['production_countries'].apply(self._parse_json_list)
        df['spoken_languages_list'] = df['spoken_languages'].apply(self._parse_json_list)
        df['belongs_to_collection_dict'] = df['belongs_to_collection'].apply(self._parse_belong_collection)
        
        # Fill missing number values with 0
        df['id'] = df['id'].astype(int)
        df['budget'] = df['budget'].fillna(0).astype(int)
        df['revenue'] = df['revenue'].fillna(0).astype(int)
        df['runtime'] = df['runtime'].fillna(0).astype(int)
        df['vote_count'] = df['vote_count'].fillna(0).astype(int)
        df['vote_average'] = df['vote_average'].fillna(0)
        df['vote_count'] = df['vote_count'].fillna(0)
        df['popularity'] = df['popularity'].fillna(0)
        
        # Clean text fields
        df['overview'] = df['overview'].fillna('')
        df['tagline'] = df['tagline'].fillna('')
        df['imdb_id'] = df['imdb_id'].fillna('')
        df['original_language'] = df['original_language'].fillna('unknown')

        clean_columns = [
            'id', 'title', 'original_title', 'overview', 'tagline', 'release_date', 'year',
            'runtime', 'budget', 'revenue', 'vote_average', 'vote_count', 'popularity',
            'imdb_id', 'original_language',
            'genres_list', 'production_companies_list', 'production_countries_list',
            'spoken_languages_list', 'belongs_to_collection_dict'
        ]

        df_clean = df[clean_columns].copy()
        df_clean = df_clean.rename(columns={'id': 'movie_id'})
        self.cleaned_datasets['movies'] = df_clean
        
        return df_clean
    
    def clean_credits(self):
        """Clean and structure credits data."""
        print(f"\nCLEANING CREDITS DATA...")
        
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
        
        return df_clean
    
    def clean_keywords(self):
        """Clean keywords data."""
        print(f"\nCLEANING KEYWORDS DATA...")
        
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
        
        return df_clean
    
    def clean_ratings(self):
        """Clean ratings data."""
        print(f"\nCLEANING RATINGS DATA...")
        
        df = self.datasets['ratings'].copy()
        df['rated_at'] = pd.to_datetime(df['timestamp'], unit='s')
        
        # Select relevant columns
        df_clean = df[['userId', 'movieId', 'rating', 'rated_at']].copy()
        df_clean = df_clean.rename(columns={
            'userId': 'user_id',
            'movieId': 'movielens_id',
            'rated_at': 'timestamp'
        })
        
        self.cleaned_datasets['ratings'] = df_clean
        
        return df_clean
    
    def clean_links(self):
        """Create mapping between MovieLens and TMDB IDs."""
        print(f"\nCLEANING LINKS DATA...")
        
        df = self.datasets['links'].copy()
        
        # Remove rows where tmdbId is missing
        df = df[df['tmdbId'].notna()]
        
        # Convert to appropriate types
        df['tmdbId'] = pd.to_numeric(df['tmdbId'], errors='coerce')
        df = df[df['tmdbId'].notna()]
        df['tmdbId'] = df['tmdbId'].astype(int)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['movieId'])
        
        # Select relevant columns
        df_clean = df[['movieId', 'tmdbId', 'imdbId']].copy()
        df_clean = df_clean.rename(columns={
            'movieId': 'movielens_id',
            'tmdbId': 'tmdb_id',
            'imdbId': 'imdb_id'
        })
        
        print(f"Created {len(df_clean)} MovieLens to TMDB mappings")
        
        self.cleaned_datasets['links'] = df_clean
        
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
    
    def _parse_belong_collection(self, json_str):
        """Parse JSON string containing a dictionary."""
        if pd.isna(json_str) or json_str == '':
            return {}
        
        try:
            parsed = ast.literal_eval(json_str)
            if isinstance(parsed, dict):
                clean_coll = {
                    'id': parsed.get('id'),
                    'name': parsed.get('name'),
                }
                return clean_coll
            return {}
        except:
            return {}
    
    def _parse_cast_crew(self, json_str):
        """Parse cast or crew JSON data."""
        if pd.isna(json_str) or json_str == '':
            return []
        
        try:
            parsed = ast.literal_eval(json_str)
            if isinstance(parsed, list):
                result = []
                for person in parsed:
                    if isinstance(person, dict):
                        clean_person = {
                            'id': person.get('id'),
                            'name': person.get('name'),
                            'gender': person.get('gender'),
                        }
                        
                        # Additional fields for cast
                        if 'character' in person:
                            clean_person['character'] = person.get('character')
                            clean_person['order'] = person.get('order')  # Billing order for cast
                        
                        # Additional fields for crew
                        if 'job' in person:
                            clean_person['job'] = person.get('job')
                            clean_person['department'] = person.get('department')
                        
                        result.append(clean_person)
                
                return result
            return []
        except:
            return []

    def prepare_for_mongodb(self):
        """Convert all datasets to MongoDB-ready format."""
        print(f"\nPREPARING FOR MONGODB...")
        
        mongodb_ready = {}
        
        for collection_name, df in self.cleaned_datasets.items():
            if collection_name == 'ratings':
                print(f"-> Processing 'ratings' in batches to save memory...")
                pass
            else:
                records = self._convert_df_to_records(df)
                mongodb_ready[collection_name] = records
                print(f"✓ Prepared {collection_name}: {len(records)} documents")
        
        return mongodb_ready
    
    def _convert_df_to_records(self, df):
        """Convert a DataFrame to a list of dictionaries with proper type conversion."""
        records = df.to_dict('records')
        
        for record in records:
            for key, value in record.items():
                # Handling type conversion from numpy to native Python types
                if value is None:
                    record[key] = None
                elif isinstance(value, (list, dict)):
                    record[key] = value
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
        return records
    
    def insert_data(self, mongodb_ready_data, batch_size=50000):
        """
        Insert data. Handles 'ratings' specially for memory efficiency.
        mongodb_ready_data contains the converted small collections.
        """
        connector = DbConnector()
        try:
            for collection_name, records in mongodb_ready_data.items():
                if records:
                    collection = connector.get_collection(collection_name)
                    collection.insert_many(records)
                    print(f"Inserted {len(records)} documents into '{collection_name}'")

            if 'ratings' in self.cleaned_datasets:
                print(f"\nInserting 'ratings' in batches of {batch_size}...")
                df_ratings = self.cleaned_datasets['ratings']
                collection = connector.get_collection('ratings')
                
                total_inserted = 0
                batch_records = []
                
                for row in df_ratings.itertuples(index=False):
                    record = {
                        'user_id': int(row.user_id),
                        'movielens_id': int(row.movielens_id),
                        'rating': float(row.rating),
                        'timestamp': row.timestamp.to_pydatetime()
                    }
                    batch_records.append(record)
                    
                    if len(batch_records) >= batch_size:
                        collection.insert_many(batch_records)
                        total_inserted += len(batch_records)
                        print(f" -> Inserted {total_inserted} ratings so far...")
                        batch_records = []

                if batch_records:
                    collection.insert_many(batch_records)
                    total_inserted += len(batch_records)
                
                print(f"✓ Inserted all {total_inserted} documents into 'ratings'")
            
            # Create text index for movies collection (Task 7)
            print(f"\nCreating text index on movies collection...")
            movies_collection = connector.get_collection('movies')
            try:
                movies_collection.create_index([("overview", "text"), ("tagline", "text")])
                print("✓ Created text index on overview and tagline fields")
            except Exception as e:
                print(f"Note: Text index creation - {e}")

        except errors.BulkWriteError as bwe:
            print("Error inserting documents:", bwe.details)
        except Exception as e:
            print(f"An unexpected error occurred during insertion: {e}")
        finally:
            connector.close_connection()
    
    def run_cleaning_pipeline(self):
        """Run the complete data cleaning pipeline."""
        
        self.clean_movies_metadata()
        self.clean_credits()
        self.clean_keywords()
        self.clean_links()
        self.clean_ratings()
        mongodb_data = self.prepare_for_mongodb()
        
        print(f"\n" + "=" * 60)
        print("DATA CLEANING COMPLETE")
        print("=" * 60)
        
        return mongodb_data

def main():
    """Main function to run the data cleaning pipeline."""
    cleaner = MoviesDataCleaner()
    cleaned_data = cleaner.run_cleaning_pipeline()
    cleaner.insert_data(cleaned_data)

    # Save cleaned data to JSON files for inspection
    
    for collection_name, data in cleaned_data.items():
        with open(f'cleaned_{collection_name}.json', 'w') as f:
            json.dump(data[:5], f, indent=2, default=str)  # Save first 5 records as examples
        print(f"✓ Saved sample of {collection_name} to cleaned_{collection_name}.json")

if __name__ == "__main__":
    main()