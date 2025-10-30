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
                
    def _print_tabulated(self, results, title, columns=None):
        """Helper to print aggregation results using tabulate."""
        print(f"\n{title}\n")
        if results:
            formatted_results = []
            for r in results:
                formatted_row = {}
                for k, v in r.items():
                    if isinstance(v, (int, float)) and abs(v) >= 10000:
                        formatted_row[k] = f"{v:,.0f}"
                    else:
                        formatted_row[k] = v
                formatted_results.append(formatted_row)

            # If columns are specified, enforce order
            if columns:
                headers = columns
                rows = [[r.get(c, "") for c in columns] for r in formatted_results]
            else:
                headers = formatted_results[0].keys()
                rows = [r.values() for r in formatted_results]

            print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))
        else:
            print("No results found.")


    def task1(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline1))
        self._print_tabulated(
            results, "Task 1: Top 10 Directors by Median Revenue (min 5 movies)", 
            columns=[
                "director", 
                "movie_count", 
                "median_revenue", 
                "mean_vote_average"
                ]
            )

    def task2(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline2))
        self._print_tabulated(
            results, "Task 2: Actor Pairs with ≥ 3 Co-Appearances",
            columns=[
                "actor_1",
                "actor_2",
                "co_appearances",
                "vote_average"
                ]
            )

    def task3(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline3))
        self._print_tabulated(
            results, "Task 3: Top 10 Actors with Widest Genre Breadth"
            , columns=[
                "actor", 
                "movie_count", 
                "genre_breadth", 
                "example_genres"
                ]
            )

    def task4(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline4))
        self._print_tabulated(
            results,
            "Task 4: Top 10 Film Collections by Total Revenue",
            columns=[
                "collection_name",
                "movie_count",
                "total_revenue",
                "median_vote_average",
                "earliest_release",
                "latest_release"
            ]
        )

    def task5(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline5))
        self._print_tabulated(
            results, "Task 5: Median Runtime by Decade and Primary Genres",
            columns=[
                "decade", 
                "movie_count", 
                "median_runtime", 
                "primary_genres"
                ]
            )

    def task6(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline6))
        self._print_tabulated(
            results, "Task 6: Female Cast Proportion by Decade",
            columns=[
                "decade",
                "avg_female_ratio", 
                "movie_count"
                ]
            )

    def task7(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline7))
        self._print_tabulated(
            results, "Task 7: Top 20 Noir/Neo-Noir Movies by Vote Average",
            columns=["title", "year", "vote_average", "vote_count"])

    def task8(self):
        results = list(self.db.credits.aggregate(pipelines.pipeline8))
        self._print_tabulated(
            results, "Task 8: Top Director–Actor Pairs by Mean Vote Average",
            columns=[
                "director_actor_pair",
                "count",
                "avg_vote",
                "mean_revenue",
                "movies"
                ]
            )

    def task9(self):
        results = list(self.db.movies.aggregate(pipelines.pipeline9))
        self._print_tabulated(
            results, "Task 9: Top 10 Non-English Languages Produced in US or by US Companies",
            columns=[
                "language",
                "count",
                "example_title"
                ]
            )

    def _print_task10(self, data, title):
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

        active_users = list(self.db.ratings.aggregate(pipelines.pipeline10_helper))
        active_user_ids = [u["_id"] for u in active_users]

        results = list(self.db.ratings.aggregate(pipelines.pipeline10(active_user_ids)))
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

def main():
    program = None
    try:
        program = TaskSolutions()
        program.inspectDB()
        program.task1()
        program.task2()
        program.task3()
        program.task4()
        program.task5()
        program.task6()
        program.task7()
        program.task8()
        program.task9()
        program.task10()
        
    except Exception as e:
        print("ERROR: Failed to use database:", e)
    finally:
        if program:
            program.connection.close_connection()

if __name__ == '__main__':
    main()
