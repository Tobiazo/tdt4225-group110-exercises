"""
MongoDB Queries for Assignment 3 - Tasks 4-7 (CORRECT VERSION)
"""
from DbConnector import DbConnector
from tabulate import tabulate
import statistics


class MovieQueriesCorrect:
    def __init__(self):
        self.connection = DbConnector()
        self.db = self.connection.db
    
    def task4_collection_revenue(self):
        """
        Task 4: For film collections (belongs_to_collection.name not null) with ≥3 movies,
        which 10 collections have the largest total revenue?
        Report: movie count, total revenue, median vote_average, earliest → latest release date
        """
        print("\n" + "="*80)
        print("TASK 4: Top 10 Film Collections by Total Revenue (≥3 movies)")
        print("="*80)
        
        pipeline = [
            # Match movies that belong to a collection
            {
                "$match": {
                    "belongs_to_collection_dict.name": {"$ne": None, "$exists": True}
                }
            },
            # Group by collection name
            {
                "$group": {
                    "_id": "$belongs_to_collection_dict.name",
                    "movie_count": {"$sum": 1},
                    "total_revenue": {"$sum": "$revenue"},
                    "vote_averages": {"$push": "$vote_average"},
                    "earliest_date": {"$min": "$release_date"},
                    "latest_date": {"$max": "$release_date"}
                }
            },
            # Filter collections with at least 3 movies
            {
                "$match": {
                    "movie_count": {"$gte": 3}
                }
            },
            # Sort by total revenue descending
            {
                "$sort": {"total_revenue": -1}
            },
            # Limit to top 10
            {
                "$limit": 10
            }
        ]
        
        results = list(self.db.movies.aggregate(pipeline))
        
        # Calculate median vote_average for each collection (MongoDB doesn't have median)
        for result in results:
            vote_averages = [v for v in result['vote_averages'] if v is not None and v > 0]
            result['median_vote_avg'] = statistics.median(vote_averages) if vote_averages else 0
        
        # Format for display
        table_data = []
        for i, r in enumerate(results, 1):
            earliest = r['earliest_date'].strftime('%Y-%m-%d') if r['earliest_date'] else 'N/A'
            latest = r['latest_date'].strftime('%Y-%m-%d') if r['latest_date'] else 'N/A'
            table_data.append([
                i,
                r['_id'],
                r['movie_count'],
                f"${r['total_revenue']:,.0f}",
                f"{r['median_vote_avg']:.2f}",
                f"{earliest} → {latest}"
            ])
        
        print(tabulate(
            table_data,
            headers=['Rank', 'Collection Name', 'Movies', 'Total Revenue', 'Median Vote', 'Date Range'],
            tablefmt='grid'
        ))
        print(f"\nTotal collections found: {len(results)}")
        
        return results
    
    def task5_runtime_by_decade_genre(self):
        """
        Task 5: By decade and primary genre (first element in genres),
        what is the median runtime and movie count?
        List sorted by decade then median runtime (desc)
        """
        print("\n" + "="*80)
        print("TASK 5: Median Runtime and Movie Count by Decade and Primary Genre")
        print("="*80)
        
        pipeline = [
            # Match movies with year, runtime, and genres
            {
                "$match": {
                    "year": {"$ne": None, "$exists": True, "$gte": 1900},
                    "runtime": {"$ne": None, "$gt": 0},
                    "genres_list": {"$ne": None, "$exists": True, "$not": {"$size": 0}}
                }
            },
            # Add decade field and primary genre
            {
                "$addFields": {
                    "decade": {
                        "$concat": [
                            {"$toString": {"$subtract": [
                                {"$multiply": [{"$floor": {"$divide": ["$year", 10]}}, 10]},
                                0
                            ]}},
                            "s"
                        ]
                    },
                    "primary_genre": {"$arrayElemAt": ["$genres_list", 0]}
                }
            },
            # Group by decade and primary genre
            {
                "$group": {
                    "_id": {
                        "decade": "$decade",
                        "genre": "$primary_genre"
                    },
                    "movie_count": {"$sum": 1},
                    "runtimes": {"$push": "$runtime"}
                }
            },
            # Sort by decade and will sort by median runtime after calculation
            {
                "$sort": {"_id.decade": 1}
            }
        ]
        
        results = list(self.db.movies.aggregate(pipeline))
        
        # Calculate median runtime for each group
        processed_results = []
        for result in results:
            runtimes = [r for r in result['runtimes'] if r is not None and r > 0]
            median_runtime = statistics.median(runtimes) if runtimes else 0
            processed_results.append({
                'decade': result['_id']['decade'],
                'genre': result['_id']['genre'],
                'movie_count': result['movie_count'],
                'median_runtime': median_runtime
            })
        
        # Sort by decade then median runtime descending
        processed_results.sort(key=lambda x: (x['decade'], -x['median_runtime']))
        
        # Format for display (show top 50 to keep output manageable)
        table_data = []
        for i, r in enumerate(processed_results[:50], 1):
            table_data.append([
                i,
                r['decade'],
                r['genre'],
                r['movie_count'],
                f"{r['median_runtime']:.1f} min"
            ])
        
        print(tabulate(
            table_data,
            headers=['#', 'Decade', 'Primary Genre', 'Movie Count', 'Median Runtime'],
            tablefmt='grid'
        ))
        print(f"\nShowing top 50 of {len(processed_results)} decade-genre combinations")
        
        return processed_results
    
    def task6_female_cast_proportion(self):
        """
        Task 6: For each movie's top-billed 5 cast (by order), what is the proportion of female cast?
        Aggregate by decade and list decades sorted by average female proportion (desc)
        """
        print("\n" + "="*80)
        print("TASK 6: Female Cast Proportion in Top 5 Billing by Decade")
        print("="*80)
        
        print("Processing credits data (this may take a moment)...")
        
        # Process in two steps for better performance
        # Step 1: Get all credits
        credits_cursor = self.db.credits.find({}, {"movie_id": 1, "cast_list": 1})
        credits_by_movie = {}
        for credit in credits_cursor:
            credits_by_movie[credit['movie_id']] = credit.get('cast_list', [])
        
        print(f"Loaded credits for {len(credits_by_movie)} movies")
        
        # Step 2: Get movies with year and process
        movies_cursor = self.db.movies.find(
            {"year": {"$ne": None, "$exists": True, "$gte": 1900}},
            {"movie_id": 1, "year": 1}
        )
        
        decade_stats = {}
        movies_processed = 0
        
        for movie in movies_cursor:
            movie_id = movie.get('movie_id')
            if not movie_id or movie_id not in credits_by_movie:
                continue
            
            cast_list = credits_by_movie[movie_id]
            if not cast_list:
                continue
            
            # Get top 5 cast members by order with known gender
            top_5_cast = sorted(
                [c for c in cast_list if c.get('order') is not None and c.get('gender') is not None],
                key=lambda x: x['order']
            )[:5]
            
            if not top_5_cast:
                continue
            
            # Calculate female proportion (gender: 1=female, 2=male)
            female_count = sum(1 for c in top_5_cast if c.get('gender') == 1)
            female_proportion = female_count / len(top_5_cast)
            
            # Decade calculation
            decade = int(movie['year'] // 10 * 10)
            if decade not in decade_stats:
                decade_stats[decade] = {'proportions': [], 'movie_count': 0}
            
            decade_stats[decade]['proportions'].append(female_proportion)
            decade_stats[decade]['movie_count'] += 1
            movies_processed += 1
        
        print(f"Analyzed {movies_processed} movies with cast data")
        
        # Calculate average female proportion per decade
        decade_results = []
        for decade, stats in decade_stats.items():
            avg_proportion = statistics.mean(stats['proportions']) if stats['proportions'] else 0
            decade_results.append({
                'decade': f"{int(decade)}s",
                'avg_female_proportion': avg_proportion,
                'movie_count': stats['movie_count']
            })
        
        # Sort by average female proportion descending
        decade_results.sort(key=lambda x: -x['avg_female_proportion'])
        
        # Format for display
        table_data = []
        for i, r in enumerate(decade_results, 1):
            table_data.append([
                i,
                r['decade'],
                f"{r['avg_female_proportion']*100:.2f}%",
                r['movie_count']
            ])
        
        print(tabulate(
            table_data,
            headers=['Rank', 'Decade', 'Avg Female Proportion', 'Movies Analyzed'],
            tablefmt='grid'
        ))
        print(f"\nTotal decades analyzed: {len(decade_results)}")
        
        return decade_results
    
    def task7_noir_movies(self):
        """
        Task 7: Using text search over overview and tagline, which 20 movies matching 
        "noir" or "neo-noir" (and vote_count ≥ 50) have the highest vote_average?
        Return: title, year, vote_average, vote_count
        """
        print("\n" + "="*80)
        print("TASK 7: Top 20 Noir/Neo-Noir Movies by Vote Average (vote_count ≥ 50)")
        print("="*80)
        
        # Use text search for "noir" or "neo-noir"
        query = {
            "$text": {"$search": "noir neo-noir"},
            "vote_count": {"$gte": 50}
        }
        
        projection = {
            "title": 1,
            "year": 1,
            "vote_average": 1,
            "vote_count": 1,
            "score": {"$meta": "textScore"}
        }
        
        # Execute query sorted by vote_average (not text score)
        results = list(
            self.db.movies
            .find(query, projection)
            .sort([("vote_average", -1)])
            .limit(20)
        )
        
        # Format for display
        table_data = []
        for i, movie in enumerate(results, 1):
            year = int(movie.get('year')) if movie.get('year') else 'N/A'
            table_data.append([
                i,
                movie.get('title', 'Unknown'),
                year,
                f"{movie.get('vote_average', 0):.2f}",
                movie.get('vote_count', 0)
            ])
        
        print(tabulate(
            table_data,
            headers=['Rank', 'Title', 'Year', 'Vote Average', 'Vote Count'],
            tablefmt='grid'
        ))
        print(f"\nTotal movies found: {len(results)}")
        
        return results
    
    def run_all_queries(self):
        """Run all queries for tasks 4-7"""
        print("\n" + "█"*80)
        print("█" + " "*78 + "█")
        print("█" + "  MONGODB QUERIES - ASSIGNMENT 3 (TASKS 4-7) - CORRECT VERSION".center(78) + "█")
        print("█" + " "*78 + "█")
        print("█"*80)
        
        try:
            # Task 4
            self.task4_collection_revenue()
            
            # Task 5
            self.task5_runtime_by_decade_genre()
            
            # Task 6
            self.task6_female_cast_proportion()
            
            # Task 7
            self.task7_noir_movies()
            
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
    queries = MovieQueriesCorrect()
    queries.run_all_queries()


if __name__ == "__main__":
    main()
