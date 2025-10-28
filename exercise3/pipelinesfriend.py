"""Lightweight aggregation pipelines that operate on precomputed result collections.

Run `precompute_results.py` whenever the underlying data is refreshed. After that,
these pipelines execute quickly because they read from the small `res_*` collections.
"""

# Task 1 – Directors by median revenue
pipeline1 = [
    {"$sort": {"Median Revenue": -1, "Mean Vote": -1, "Movies": -1}},
    {"$limit": 10},
]

# Task 2 – Actor pairs with co-appearances
pipeline2 = [
    {
        "$sort": {
            "Co-Appearances": -1,
            "Average Vote": -1,
            "Actor A": 1,
            "Actor B": 1,
        }
    },
    {"$limit": 25},
]

# Task 3 – Actors with widest genre breadth
pipeline3 = [
    {
        "$sort": {
            "Genre Count": -1,
            "Movie Count": -1,
            "Actor": 1,
        }
    },
    {"$limit": 10},
]

# Task 4 – Film collections by total revenue
pipeline4 = [
    {"$sort": {"Total Revenue": -1, "Median Vote": -1, "Movies": -1}},
    {"$limit": 10},
]

# Task 5 – Median runtime by decade and primary genre
pipeline5 = [
    {"$sort": {"Decade": 1, "Median Runtime": -1, "Movie Count": -1}},
]

# Task 6 – Female proportion in top-billed cast
pipeline6 = [
    {"$sort": {"Avg Female %": -1, "Movies": -1}},
]

# Task 7 – Noir / neo-noir titles
pipeline7 = [
    {"$sort": {"Vote Average": -1, "Vote Count": -1, "Year": 1, "Title": 1}},
    {"$limit": 20},
]

# Task 8 – Director–actor collaborations
pipeline8 = [
    {"$match": {"Film Count": {"$gte": 3}}},
    {
        "$sort": {
            "Mean Vote": -1,
            "Mean Revenue": -1,
            "Film Count": -1,
            "Director": 1,
            "Actor": 1,
        }
    },
    {"$limit": 20},
]

# Task 9 – Non-English languages with US involvement
pipeline9 = [
    {"$sort": {"Movie Count": -1, "Language": 1}},
    {"$limit": 10},
]

# Task 10 – User metrics (diversity)
pipeline10_diverse = [
    {
        "$sort": {
            "genre_count": -1,
            "ratings_count": -1,
            "rating_variance": -1,
        }
    },
    {"$limit": 10},
]

# Task 10 – User metrics (variance)
pipeline10_variance = [
    {
        "$sort": {
            "rating_variance": -1,
            "genre_count": -1,
            "ratings_count": -1,
        }
    },
    {"$limit": 10},
]
