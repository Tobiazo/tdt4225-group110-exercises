"""
MongoDB Queries for Assignment 3 - Tasks 4-7
"""
from DbConnector import DbConnector
from tabulate import tabulate


class MovieQueries:
    def __init__(self):
        self.connection = DbConnector()
        self.db = self.connection.db
    
    def task4_highest_rated_movies(self):
        """
        Task 4: Find the 20 movies with the highest average rating.
        Display: Movie title and average rating
        """
        print("\n" + "="*80)
        print("TASK 4: Top 20 Movies with Highest Average Rating")
        print("="*80)
        
        pipeline = [
            # Group ratings by movielens_id and calculate average
            {
                "$group": {
                    "_id": "$movielens_id",
                    "avg_rating": {"$avg": "$rating"},
                    "rating_count": {"$sum": 1}
                }
            },
            # Only include movies with at least some ratings to avoid outliers
            {
                "$match": {
                    "rating_count": {"$gte": 100}  # At least 100 ratings for significance
                }
            },
            # Sort by average rating descending
            {
                "$sort": {"avg_rating": -1}
            },
            # Limit to top 20
            {
                "$limit": 20
            },
            # Lookup links to get TMDB ID
            {
                "$lookup": {
                    "from": "links",
                    "localField": "_id",
                    "foreignField": "movielens_id",
                    "as": "link_info"
                }
            },
            # Unwind the link info
            {
                "$unwind": {
                    "path": "$link_info",
                    "preserveNullAndEmptyArrays": True
                }
            },
            # Lookup movie details using TMDB ID
            {
                "$lookup": {
                    "from": "movies",
                    "localField": "link_info.tmdb_id",
                    "foreignField": "movie_id",
                    "as": "movie_info"
                }
            },
            # Unwind the movie info
            {
                "$unwind": {
                    "path": "$movie_info",
                    "preserveNullAndEmptyArrays": True
                }
            },
            # Project only needed fields
            {
                "$project": {
                    "_id": 0,
                    "movielens_id": "$_id",
                    "title": {"$ifNull": ["$movie_info.title", "Unknown Movie"]},
                    "avg_rating": 1,
                    "rating_count": 1
                }
            }
        ]
        
        results = list(self.db.ratings.aggregate(pipeline))
        
        # Format for display
        table_data = [
            [i+1, r['title'], f"{r['avg_rating']:.3f}", r['rating_count']]
            for i, r in enumerate(results)
        ]
        
        print(tabulate(
            table_data,
            headers=['Rank', 'Movie Title', 'Avg Rating', 'Total Ratings'],
            tablefmt='grid'
        ))
        print(f"\nTotal movies found: {len(results)}")
        
        return results
    
    def task5_most_active_users(self):
        """
        Task 5: Find the 20 users who have given the most ratings.
        Display: User ID and number of ratings
        """
        print("\n" + "="*80)
        print("TASK 5: Top 20 Most Active Users (by number of ratings)")
        print("="*80)
        
        pipeline = [
            # Group by user_id and count ratings
            {
                "$group": {
                    "_id": "$user_id",
                    "rating_count": {"$sum": 1}
                }
            },
            # Sort by rating count descending
            {
                "$sort": {"rating_count": -1}
            },
            # Limit to top 20
            {
                "$limit": 20
            },
            # Project for display
            {
                "$project": {
                    "_id": 0,
                    "user_id": "$_id",
                    "rating_count": 1
                }
            }
        ]
        
        results = list(self.db.ratings.aggregate(pipeline))
        
        # Format for display
        table_data = [
            [i+1, r['user_id'], r['rating_count']]
            for i, r in enumerate(results)
        ]
        
        print(tabulate(
            table_data,
            headers=['Rank', 'User ID', 'Number of Ratings'],
            tablefmt='grid'
        ))
        print(f"\nTotal users found: {len(results)}")
        
        return results
    
    def task6_most_rated_movies(self):
        """
        Task 6: Find the top 10 movies with the most ratings.
        Display: Movie title and number of ratings
        """
        print("\n" + "="*80)
        print("TASK 6: Top 10 Movies with Most Ratings")
        print("="*80)
        
        pipeline = [
            # Group by movielens_id and count ratings
            {
                "$group": {
                    "_id": "$movielens_id",
                    "rating_count": {"$sum": 1}
                }
            },
            # Sort by rating count descending
            {
                "$sort": {"rating_count": -1}
            },
            # Limit to top 10
            {
                "$limit": 10
            },
            # Lookup links to get TMDB ID
            {
                "$lookup": {
                    "from": "links",
                    "localField": "_id",
                    "foreignField": "movielens_id",
                    "as": "link_info"
                }
            },
            # Unwind the link info
            {
                "$unwind": {
                    "path": "$link_info",
                    "preserveNullAndEmptyArrays": True
                }
            },
            # Lookup movie details using TMDB ID
            {
                "$lookup": {
                    "from": "movies",
                    "localField": "link_info.tmdb_id",
                    "foreignField": "movie_id",
                    "as": "movie_info"
                }
            },
            # Unwind the movie info
            {
                "$unwind": {
                    "path": "$movie_info",
                    "preserveNullAndEmptyArrays": True
                }
            },
            # Project only needed fields
            {
                "$project": {
                    "_id": 0,
                    "movielens_id": "$_id",
                    "title": {"$ifNull": ["$movie_info.title", "Unknown Movie"]},
                    "rating_count": 1
                }
            }
        ]
        
        results = list(self.db.ratings.aggregate(pipeline))
        
        # Format for display
        table_data = [
            [i+1, r['title'], r['rating_count']]
            for i, r in enumerate(results)
        ]
        
        print(tabulate(
            table_data,
            headers=['Rank', 'Movie Title', 'Number of Ratings'],
            tablefmt='grid'
        ))
        print(f"\nTotal movies found: {len(results)}")
        
        return results
    
    def task7_love_movies_2000(self):
        """
        Task 7: Find movies released in 2000 that have the word "love" 
        in their overview using MongoDB text search.
        Display: Movie title and overview snippet
        """
        print("\n" + "="*80)
        print("TASK 7: Movies from 2000 with 'love' in Overview (Text Search)")
        print("="*80)
        
        # Use MongoDB text search
        query = {
            "$text": {"$search": "love"},
            "year": 2000
        }
        
        # Project with text score and limit fields
        projection = {
            "title": 1,
            "overview": 1,
            "year": 1,
            "score": {"$meta": "textScore"}
        }
        
        # Execute query with sort by text score
        results = list(
            self.db.movies
            .find(query, projection)
            .sort([("score", {"$meta": "textScore"})])
        )
        
        print(f"\nFound {len(results)} movies from 2000 with 'love' in overview:\n")
        
        # Display results
        for i, movie in enumerate(results, 1):
            overview = movie.get('overview', 'No overview available')
            # Truncate long overviews
            if len(overview) > 150:
                overview = overview[:147] + "..."
            
            print(f"{i}. {movie['title']}")
            print(f"   Overview: {overview}")
            print(f"   Text Score: {movie.get('score', 0):.2f}")
            print()
        
        print(f"Total movies found: {len(results)}")
        
        return results
    
    def run_all_queries(self):
        """Run all queries for tasks 4-7"""
        print("\n" + "█"*80)
        print("█" + " "*78 + "█")
        print("█" + "  MONGODB QUERIES - ASSIGNMENT 3 (TASKS 4-7)".center(78) + "█")
        print("█" + " "*78 + "█")
        print("█"*80)
        
        try:
            # Task 4
            self.task4_highest_rated_movies()
            
            # Task 5
            self.task5_most_active_users()
            
            # Task 6
            self.task6_most_rated_movies()
            
            # Task 7
            self.task7_love_movies_2000()
            
            print("\n" + "█"*80)
            print("█" + "  ALL QUERIES COMPLETED SUCCESSFULLY!".center(78) + "█")
            print("█"*80)
            
        except Exception as e:
            print(f"\n❌ Error running queries: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.connection.close_connection()


def main():
    """Main execution function"""
    queries = MovieQueries()
    queries.run_all_queries()


if __name__ == "__main__":
    main()
