"""Precompute result snapshots for each task using pure PyMongo logic.

Run this script after refreshing the MongoDB data (e.g. after run_full_cleaning.py).
It stores the final tables in collections prefixed with `res_`, which can then be
queried quickly from the notebook or friend-style pipelines.
"""

from collections import defaultdict
from itertools import combinations
from statistics import mean, median
from typing import Any, Dict, List

from DbConnector import DbConnector


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def task1(db) -> List[Dict[str, Any]]:
    movies_info: Dict[int, Dict[str, Any]] = {}
    for movie in db.movies.find({}, {"movie_id": 1, "revenue": 1, "vote_average": 1, "_id": 0}):
        movie_id = movie.get("movie_id")
        if movie_id is None:
            continue
        revenue = movie.get("revenue")
        vote = movie.get("vote_average")
        movies_info[movie_id] = {
            "revenue": float(revenue) if _is_number(revenue) else None,
            "vote_average": float(vote) if _is_number(vote) else None,
        }

    director_movies: Dict[tuple, set] = defaultdict(set)
    for doc in db.credits.find({}, {"movie_id": 1, "crew_list": 1, "_id": 0}):
        movie_id = doc.get("movie_id")
        if movie_id is None:
            continue
        for crew_member in doc.get("crew_list") or []:
            if not isinstance(crew_member, dict):
                continue
            if crew_member.get("job") != "Director":
                continue
            director_id = crew_member.get("id")
            director_name = crew_member.get("name")
            if director_id is None or not director_name:
                continue
            director_movies[(int(director_id), director_name)].add(movie_id)

    results: List[Dict[str, Any]] = []
    for (director_id, director_name), movie_ids in director_movies.items():
        if len(movie_ids) < 5:
            continue
        revenues: List[float] = []
        votes: List[float] = []
        for movie_id in movie_ids:
            info = movies_info.get(movie_id)
            if not info:
                continue
            if info["revenue"] is not None:
                revenues.append(info["revenue"])
            if info["vote_average"] is not None:
                votes.append(info["vote_average"])

        if not revenues:
            continue

        revenues.sort()
        med_rev = median(revenues)
        mean_vote = round(mean(votes), 2) if votes else 0.0

        results.append(
            {
                "Director": director_name,
                "Movies": len(movie_ids),
                "Median Revenue": med_rev,
                "Mean Vote": mean_vote,
            }
        )

    results.sort(key=lambda x: (-x["Median Revenue"], -x["Mean Vote"], -x["Movies"], x["Director"]))
    return results[:10]


def task2(db) -> List[Dict[str, Any]]:
    movie_votes: Dict[int, float] = {}
    for movie in db.movies.find({}, {"movie_id": 1, "vote_average": 1, "_id": 0}):
        movie_id = movie.get("movie_id")
        vote = movie.get("vote_average")
        if movie_id is None or not _is_number(vote):
            continue
        movie_votes[movie_id] = float(vote)

    pair_stats: Dict[tuple, Dict[str, Any]] = {}
    for doc in db.credits.find({}, {"movie_id": 1, "cast_list": 1, "_id": 0}):
        movie_id = doc.get("movie_id")
        vote = movie_votes.get(movie_id)
        if movie_id is None or vote is None:
            continue

        actors_dict: Dict[int, str] = {}
        for cast_member in doc.get("cast_list") or []:
            if not isinstance(cast_member, dict):
                continue
            actor_id = cast_member.get("id")
            actor_name = cast_member.get("name")
            if actor_id is None or not actor_name:
                continue
            actors_dict[int(actor_id)] = actor_name

        actors = sorted(actors_dict.items(), key=lambda x: x[1])
        if len(actors) < 2:
            continue

        for (actor1_id, actor1_name), (actor2_id, actor2_name) in combinations(actors, 2):
            key = (actor1_id, actor2_id)
            stats = pair_stats.setdefault(
                key,
                {"actor1_name": actor1_name, "actor2_name": actor2_name, "count": 0, "vote_sum": 0.0},
            )
            stats["count"] += 1
            stats["vote_sum"] += vote

    results: List[Dict[str, Any]] = []
    for stats in pair_stats.values():
        if stats["count"] < 3:
            continue
        results.append(
            {
                "Actor A": stats["actor1_name"],
                "Actor B": stats["actor2_name"],
                "Co-Appearances": stats["count"],
                "Average Vote": round(stats["vote_sum"] / stats["count"], 2),
            }
        )

    results.sort(key=lambda x: (-x["Co-Appearances"], -x["Average Vote"], x["Actor A"], x["Actor B"]))
    return results[:20]


def task3(db) -> List[Dict[str, Any]]:
    movie_genres: Dict[int, List[str]] = {}
    for movie in db.movies.find({}, {"movie_id": 1, "genres_list": 1, "_id": 0}):
        movie_id = movie.get("movie_id")
        genres = movie.get("genres_list") or []
        if movie_id is None:
            continue
        movie_genres[movie_id] = [g for g in genres if g]

    actor_movies: Dict[tuple, set] = defaultdict(set)
    actor_genres: Dict[tuple, set] = defaultdict(set)

    for doc in db.credits.find({}, {"movie_id": 1, "cast_list": 1, "_id": 0}):
        movie_id = doc.get("movie_id")
        if movie_id is None:
            continue
        genres = movie_genres.get(movie_id, [])
        for cast_member in doc.get("cast_list") or []:
            if not isinstance(cast_member, dict):
                continue
            actor_id = cast_member.get("id")
            actor_name = cast_member.get("name")
            if actor_id is None or not actor_name:
                continue
            key = (int(actor_id), actor_name)
            actor_movies[key].add(movie_id)
            actor_genres[key].update(genres)

    records: List[Dict[str, Any]] = []
    for (actor_id, actor_name), movies in actor_movies.items():
        if len(movies) < 10:
            continue
        genres = actor_genres[(actor_id, actor_name)]
        records.append(
            {
                "Actor": actor_name,
                "Movie Count": len(movies),
                "Genre Count": len(genres),
                "Sample Genres": ", ".join(sorted(genres)[:5]),
            }
        )

    records.sort(key=lambda x: (-x["Genre Count"], -x["Movie Count"], x["Actor"]))
    return records[:10]


def task4(db) -> List[Dict[str, Any]]:
    collection_data: Dict[int, Dict[str, Any]] = {}

    for movie in db.movies.find(
        {},
        {
            "movie_id": 1,
            "belongs_to_collection_dict": 1,
            "revenue": 1,
            "vote_average": 1,
            "release_date": 1,
            "_id": 0,
        },
    ):
        collection = movie.get("belongs_to_collection_dict")
        if not isinstance(collection, dict):
            continue
        coll_id = collection.get("id")
        coll_name = collection.get("name")
        if coll_id is None or not coll_name:
            continue

        data = collection_data.setdefault(
            int(coll_id),
            {
                "Collection": coll_name,
                "movie_ids": set(),
                "revenues": [],
                "votes": [],
                "earliest": None,
                "latest": None,
            },
        )

        movie_id = movie.get("movie_id")
        if movie_id is not None:
            data["movie_ids"].add(movie_id)

        revenue = movie.get("revenue")
        if _is_number(revenue):
            data["revenues"].append(float(revenue))

        vote = movie.get("vote_average")
        if _is_number(vote):
            data["votes"].append(float(vote))

        release_date = movie.get("release_date")
        if release_date:
            if data["earliest"] is None or release_date < data["earliest"]:
                data["earliest"] = release_date
            if data["latest"] is None or release_date > data["latest"]:
                data["latest"] = release_date

    results: List[Dict[str, Any]] = []
    for data in collection_data.values():
        movie_count = len(data["movie_ids"])
        if movie_count < 3 or not data["revenues"]:
            continue
        med_rev = median(sorted(data["revenues"]))
        med_vote = median(sorted(data["votes"])) if data["votes"] else 0.0
        results.append(
            {
                "Collection": data["Collection"],
                "Movies": movie_count,
                "Total Revenue": sum(data["revenues"]),
                "Median Vote": round(med_vote, 2),
                "Date Range": f"{data['earliest'].date() if data['earliest'] else 'N/A'} -> "
                f"{data['latest'].date() if data['latest'] else 'N/A'}",
            }
        )

    results.sort(key=lambda x: (-x["Total Revenue"], -x["Median Vote"], -x["Movies"], x["Collection"]))
    return results[:10]


def task5(db) -> List[Dict[str, Any]]:
    decade_genre: Dict[tuple, Dict[str, Any]] = defaultdict(lambda: {"runtimes": [], "movie_ids": set()})

    for movie in db.movies.find(
        {},
        {"movie_id": 1, "release_date": 1, "runtime": 1, "genres_list": 1, "_id": 0},
    ):
        movie_id = movie.get("movie_id")
        runtime = movie.get("runtime")
        release_date = movie.get("release_date")
        genres = movie.get("genres_list") or []

        if movie_id is None or not _is_number(runtime) or release_date is None or not genres:
            continue

        year = release_date.year
        decade = f"{(year // 10) * 10}s"
        primary_genre = genres[0] or "Unknown"

        key = (decade, primary_genre)
        data = decade_genre[key]
        data["runtimes"].append(float(runtime))
        data["movie_ids"].add(movie_id)

    records: List[Dict[str, Any]] = []
    for (decade, genre), data in decade_genre.items():
        if not data["runtimes"]:
            continue
        med_runtime = median(sorted(data["runtimes"]))
        records.append(
            {
                "Decade": decade,
                "Primary Genre": genre,
                "Median Runtime": round(med_runtime, 1),
                "Movie Count": len(data["movie_ids"]),
            }
        )

    records.sort(key=lambda x: (x["Decade"], -x["Median Runtime"], -x["Movie Count"], x["Primary Genre"]))
    return records


def task6(db) -> List[Dict[str, Any]]:
    movie_years: Dict[int, int] = {}
    for movie in db.movies.find({}, {"movie_id": 1, "release_date": 1, "_id": 0}):
        movie_id = movie.get("movie_id")
        release_date = movie.get("release_date")
        if movie_id is None or release_date is None:
            continue
        year = getattr(release_date, "year", None)
        if year is None:
            continue
        movie_years[movie_id] = year

    decade_stats: Dict[int, Dict[str, Any]] = defaultdict(lambda: {"proportions": [], "movie_count": 0})
    processed_movies = set()

    for doc in db.credits.find({}, {"movie_id": 1, "cast_list": 1, "_id": 0}):
        movie_id = doc.get("movie_id")
        year = movie_years.get(movie_id)
        if year is None or movie_id in processed_movies:
            continue
        processed_movies.add(movie_id)

        cast = [
            member
            for member in (doc.get("cast_list") or [])
            if isinstance(member, dict) and member.get("gender") in (1, 2) and member.get("order") is not None
        ]
        if not cast:
            continue

        cast.sort(key=lambda x: x["order"])
        top_cast = cast[:5]
        if not top_cast:
            continue

        female = sum(1 for member in top_cast if member.get("gender") == 1)
        proportion = female / len(top_cast)
        decade = (year // 10) * 10
        decade_stats[decade]["proportions"].append(proportion)
        decade_stats[decade]["movie_count"] += 1

    results: List[Dict[str, Any]] = []
    for decade, stats in decade_stats.items():
        if not stats["proportions"]:
            continue
        avg = sum(stats["proportions"]) / len(stats["proportions"])
        results.append(
            {
                "Decade": f"{decade}s",
                "Avg Female %": round(avg * 100, 2),
                "Movies": stats["movie_count"],
            }
        )

    results.sort(key=lambda x: (-x["Avg Female %"], -x["Movies"], x["Decade"]))
    return results


def task7(db) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    seen = set()
    for doc in db.movies.find(
        {"vote_count": {"$gte": 50}},
        {"title": 1, "year": 1, "vote_average": 1, "vote_count": 1, "overview": 1, "tagline": 1, "_id": 0},
    ):
        texts = []
        overview = doc.get("overview")
        tagline = doc.get("tagline")
        if isinstance(overview, str):
            texts.append(overview.lower())
        if isinstance(tagline, str):
            texts.append(tagline.lower())
        full_text = " ".join(texts)
        if "noir" not in full_text:
            continue

        year = doc.get("year")
        if _is_number(year):
            year = int(year)
        key = (doc.get("title"), year)
        if key in seen:
            continue
        seen.add(key)
        results.append(
            {
                "Title": doc.get("title"),
                "Year": year,
                "Vote Average": round(float(doc.get("vote_average", 0) or 0), 2),
                "Vote Count": int(doc.get("vote_count", 0) or 0),
            }
        )

    results.sort(
        key=lambda x: (-x["Vote Average"], -x["Vote Count"], x["Year"] if x["Year"] is not None else 0, x["Title"])
    )
    return results[:20]


def task8(db) -> List[Dict[str, Any]]:
    movie_info: Dict[int, Dict[str, float]] = {}
    for movie in db.movies.find(
        {},
        {"movie_id": 1, "vote_average": 1, "vote_count": 1, "revenue": 1, "_id": 0},
    ):
        movie_id = movie.get("movie_id")
        vote_average = movie.get("vote_average")
        vote_count = movie.get("vote_count")
        revenue = movie.get("revenue")
        if movie_id is None or not _is_number(vote_average) or not _is_number(vote_count):
            continue
        movie_info[movie_id] = {
            "vote_average": float(vote_average),
            "vote_count": float(vote_count),
            "revenue": float(revenue) if _is_number(revenue) else 0.0,
        }

    pair_stats: Dict[tuple, Dict[str, Any]] = {}

    for doc in db.credits.find({}, {"movie_id": 1, "crew_list": 1, "cast_list": 1, "_id": 0}):
        movie_id = doc.get("movie_id")
        info = movie_info.get(movie_id)
        if not info or info["vote_count"] < 100:
            continue

        directors = []
        for crew_member in doc.get("crew_list") or []:
            if not isinstance(crew_member, dict):
                continue
            if crew_member.get("job") != "Director":
                continue
            director_id = crew_member.get("id")
            director_name = crew_member.get("name")
            if director_id is None or not director_name:
                continue
            directors.append((int(director_id), director_name))

        if not directors:
            continue

        actors: Dict[int, str] = {}
        for cast_member in doc.get("cast_list") or []:
            if not isinstance(cast_member, dict):
                continue
            actor_id = cast_member.get("id")
            actor_name = cast_member.get("name")
            if actor_id is None or not actor_name:
                continue
            actors[int(actor_id)] = actor_name

        if not actors:
            continue

        for director_id, director_name in directors:
            for actor_id, actor_name in actors.items():
                key = (director_id, actor_id)
                stats = pair_stats.setdefault(
                    key,
                    {"director": director_name, "actor": actor_name, "count": 0, "vote_sum": 0.0, "revenue_sum": 0.0},
                )
                stats["count"] += 1
                stats["vote_sum"] += info["vote_average"]
                stats["revenue_sum"] += info["revenue"]

    results: List[Dict[str, Any]] = []
    for stats in pair_stats.values():
        if stats["count"] <= 3:
            continue
        results.append(
            {
                "Director": stats["director"],
                "Actor": stats["actor"],
                "Film Count": stats["count"],
                "Mean Vote": round(stats["vote_sum"] / stats["count"], 2),
                "Mean Revenue": round(stats["revenue_sum"] / stats["count"], 2),
            }
        )

    results.sort(
        key=lambda x: (-x["Mean Vote"], -x["Mean Revenue"], -x["Film Count"], x["Director"], x["Actor"])
    )
    return results[:20]


def task9(db) -> List[Dict[str, Any]]:
    language_counts: Dict[str, int] = defaultdict(int)
    language_example: Dict[str, Dict[str, Any]] = {}

    for movie in db.movies.find(
        {},
        {
            "original_language": 1,
            "title": 1,
            "vote_count": 1,
            "production_countries_list": 1,
            "production_companies_list": 1,
            "_id": 0,
        },
    ):
        lang = movie.get("original_language")
        if not lang or lang == "en":
            continue

        countries = movie.get("production_countries_list") or []
        companies = movie.get("production_companies_list") or []
        if "United States of America" not in countries and "United States of America" not in companies:
            continue

        language_counts[lang] += 1
        vote_count = movie.get("vote_count") or 0
        example = language_example.get(lang)
        if example is None or vote_count > example["vote_count"]:
            language_example[lang] = {"title": movie.get("title"), "vote_count": vote_count}

    records = []
    for lang, count in language_counts.items():
        example_title = language_example.get(lang, {}).get("title", "N/A")
        records.append({"Language": lang, "Movie Count": count, "Example Title": example_title})

    records.sort(key=lambda x: (-x["Movie Count"], x["Language"]))
    return records[:10]


def task10(db) -> Dict[str, List[Dict[str, Any]]]:
    docs = list(db.user_metrics.find({}, {"_id": 0}))
    if not docs:
        return {"top_diverse": [], "top_variance": []}

    top_diverse = sorted(
        docs,
        key=lambda x: (-x.get("genre_count", 0), -x.get("ratings_count", 0), -x.get("rating_variance", 0.0)),
    )[:10]
    top_variance = sorted(
        docs,
        key=lambda x: (-x.get("rating_variance", 0.0), -x.get("genre_count", 0), -x.get("ratings_count", 0)),
    )[:10]

    return {"top_diverse": top_diverse, "top_variance": top_variance}


def _write_collection(db, name: str, documents: List[Dict[str, Any]]) -> None:
    collection = db[name]
    collection.delete_many({})
    if documents:
        collection.insert_many(documents)
    print(f"{name}: stored {len(documents)} documents")


def main():
    connector = DbConnector()
    db = connector.db

    task_results = {
        "res_task1": task1(db),
        "res_task2": task2(db),
        "res_task3": task3(db),
        "res_task4": task4(db),
        "res_task5": task5(db),
        "res_task6": task6(db),
        "res_task7": task7(db),
        "res_task8": task8(db),
        "res_task9": task9(db),
    }

    for name, docs in task_results.items():
        _write_collection(db, name, docs)

    metrics = task10(db)
    _write_collection(db, "res_task10_top_diverse", metrics.get("top_diverse", []))
    _write_collection(db, "res_task10_top_variance", metrics.get("top_variance", []))

    connector.close_connection()


if __name__ == "__main__":
    main()
