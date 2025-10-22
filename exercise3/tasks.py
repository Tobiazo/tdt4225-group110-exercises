from tabulate import tabulate
from DbConnector import DbConnector
import pipelines

class TaskSolutions:

    def __init__(self):
        self.connection = DbConnector()
        self.client = self.connection.client
        self.db = self.connection.db

    def inspectDB(self):
        """Inspect all collections and print their document fields."""
        print("\nInspecting MongoDB collections and their fields...\n")

        collections = self.db.list_collection_names()
        if not collections:
            print("No collections found in the database.")
            return

        for coll_name in collections:
            print(f"=== {coll_name.upper()} ===")
            fields = set()
            
            for doc in self.db[coll_name].find({}, projection=None, limit=100):
                fields.update(doc.keys())

            if fields:
                print(tabulate([[f] for f in sorted(fields)], headers=["Field"], tablefmt="fancy_grid"))
            else:
                print("(No documents found in this collection.)")
            print()
                

    def _print_tabulated(self, results, title):
        """Helper to print aggregation results using tabulate."""
        print(f"\n{title}\n")
        if results:
            headers = results[0].keys()
            rows = [r.values() for r in results]
            print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))
        else:
            print("No results found.")

    def task1(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline1))
        self._print_tabulated(results, "Task 1: Top 10 Directors by Median Revenue (min 5 movies)")

    def task2(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline2))
        self._print_tabulated(results, "Task 2: Actor Pairs with ≥ 3 Co-Appearances")

    def task3(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline3))
        self._print_tabulated(results, "Task 3: Top 10 Actors with Widest Genre Breadth")

    def task4(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline4))
        self._print_tabulated(results, "Task 4: Top 10 Film Collections by Total Revenue")

    def task5(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline5))
        self._print_tabulated(results, "Task 5: Median Runtime by Decade and Primary Genre")

    def task6(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline6))
        self._print_tabulated(results, "Task 6: Female Cast Proportion by Decade")

    def task7(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline7))
        self._print_tabulated(results, "Task 7: Top 20 Noir/Neo-Noir Movies by Vote Average")

    def task8(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline8))
        self._print_tabulated(results, "Task 8: Top Director–Actor Pairs by Mean Vote Average")

    def task9(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline9))
        self._print_tabulated(results, "Task 9: Top 10 Non-English Languages Produced in US or by US Companies")


    def _print_task10(self, data, title):
        """Helper to print a structured list using tabulate."""
        print(f"\n--- {title.upper()} ---\n")
        
        table_data = []
        for doc in data:
            table_data.append({
                "User ID": doc["_id"],
                "Ratings Count": doc["count"],
                "Genre Diversity": doc.get("genre_diversity", "-"),
                "Rating Variance": f"{doc.get('rating_variance', 0):.4f}"
            })
        
        if not table_data:
            print("(No results to display.)")
            return
            
        headers = table_data[0].keys()
        rows = [list(d.values()) for d in table_data]
        
        print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))

    def task10(self):
        """Find top users by genre diversity and rating variance."""
        print("\nSolving Task 10...\n")
        results = list(self.db.ratings.aggregate(pipelines.pipeline10))

        print("\nTask 10: User Ratings – Top Genre Diversity & Rating Variance\n")

        if not results or not isinstance(results[0], dict):
            print("No results returned or unexpected format.")
            return

        facet_result = results[0]

        self._print_task10(
            facet_result.get("top_diverse", []),
            "Top 10 Users by Genre Diversity"
        )
        
        self._print_task10(
            facet_result.get("top_variance", []),
            "Top 10 Users by Rating Variance"
        )
        
        
    def task10_alternative(self):
        pre_agg = [
            {"$group": {"_id": "$user_id", "rating_count": {"$sum": 1}}},
            {"$match": {"rating_count": {"$gte": 20}}},
            {"$project": {"_id": 1}}
        ]

        active_users = list(self.db.ratings.aggregate(pre_agg))
        active_user_ids = [u["_id"] for u in active_users]

        pipeline = [
        {"$match": {"user_id": {"$in": active_user_ids}}},
        {
            "$lookup": {
                "from": "links",
                "localField": "movielens_id",
                "foreignField": "movielens_id",
                "as": "link_info"
            }
        },
        {"$unwind": "$link_info"},
        {
            "$lookup": {
                "from": "movies",
                "localField": "link_info.tmdb_id",
                "foreignField": "movie_id",
                "as": "movie"
            }
        },
        {"$unwind": "$movie"},
        {
            "$group": {
                "_id": "$user_id",
                "ratings": {"$push": "$rating"},
                "genres_array": {"$push": "$movie.genres_list"},
                "count": {"$sum": 1}
            }
        },
        {
            "$project": {
                "count": 1,
                "rating_variance": {
                    "$let": {
                        "vars": {"mean": {"$avg": "$ratings"}},
                        "in": {
                            "$avg": {
                                "$map": {
                                    "input": "$ratings",
                                    "as": "r",
                                    "in": {"$pow": [{"$subtract": ["$$r", "$$mean"]}, 2]}
                                }
                            }
                        }
                    }
                },
                "genre_diversity": {
                    "$size": {
                        "$reduce": {
                            "input": "$genres_array",
                            "initialValue": [],
                            "in": {"$setUnion": ["$$value", "$$this"]}
                        }
                    }
                }
            }
        },
        {
            "$facet": {
                "top_diverse": [
                    {"$sort": {"genre_diversity": -1}},
                    {"$limit": 10}
                ],
                "top_variance": [
                    {"$sort": {"rating_variance": -1}},
                    {"$limit": 10}
                ]
            }
        }
    ]

        result = list(self.db.ratings.aggregate(pipeline))
        self._print_tabulated(result, "Task 10: User Ratings – Top Genre Diversity & Rating Variance")

def main():
    program = None
    try:
        program = TaskSolutions()
        program.inspectDB()
        # program.task8()
        # program.task9()
        # program.task10()
        # program.task1()
        # program.task2()
        # program.task3()
        # program.task4()
        # program.task5()
        # program.task6()
        # program.task7()
        
    except Exception as e:
        print("ERROR: Failed to use database:", e)
    finally:
        if program:
            program.connection.close_connection()

if __name__ == '__main__':
    main()
