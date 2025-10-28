from collections import defaultdict
from itertools import islice

from DbConnector import DbConnector

BATCH_SIZE = 10000
INSERT_BATCH = 5000


def chunked(iterable, size):
    iterator = iter(iterable)
    while True:
        batch = list(islice(iterator, size))
        if not batch:
            break
        yield batch


def main():
    connector = DbConnector()
    db = connector.db

    print("Loading link mappings...")
    movielens_to_tmdb = {}
    for doc in db['links'].find({}, {'movielens_id': 1, 'tmdb_id': 1, '_id': 0}):
        ml = doc.get('movielens_id')
        tmdb = doc.get('tmdb_id')
        if ml is None or tmdb is None:
            continue
        try:
            movielens_to_tmdb[int(ml)] = int(tmdb)
        except (TypeError, ValueError):
            continue

    print(f" -> Loaded {len(movielens_to_tmdb)} link mappings")

    print("Loading movie genre mappings...")
    movie_genres = {}
    for doc in db['movies'].find({}, {'movie_id': 1, 'genres_list': 1, '_id': 0}):
        movie_id = doc.get('movie_id')
        if movie_id is None:
            continue
        genres = [g for g in (doc.get('genres_list') or []) if g]
        try:
            movie_genres[int(movie_id)] = genres
        except (TypeError, ValueError):
            continue

    print(f" -> Loaded {len(movie_genres)} movie genre entries")

    print("Aggregating user statistics from ratings...")
    user_sum = defaultdict(float)
    user_sq = defaultdict(float)
    user_count = defaultdict(int)
    user_genres = defaultdict(set)

    cursor = db['ratings'].find(
        {},
        {'user_id': 1, 'movielens_id': 1, 'rating': 1, '_id': 0},
        batch_size=BATCH_SIZE,
        no_cursor_timeout=True,
    )

    processed = 0
    try:
        for doc in cursor:
            user_id = doc.get('user_id')
            rating = doc.get('rating')
            ml_id = doc.get('movielens_id')

            if user_id is None or rating is None or ml_id is None:
                continue

            try:
                rating = float(rating)
                ml_id = int(ml_id)
            except (TypeError, ValueError):
                continue

            tmdb_id = movielens_to_tmdb.get(ml_id)
            if tmdb_id is None:
                continue

            genres = movie_genres.get(tmdb_id)
            if genres is None:
                continue

            user_sum[user_id] += rating
            user_sq[user_id] += rating * rating
            user_count[user_id] += 1
            user_genres[user_id].update(genres)

            processed += 1
            if processed % 500000 == 0:
                print(f"   Processed {processed:,} ratings")
    finally:
        cursor.close()

    print(f"Total processed ratings: {processed:,}")

    print("Preparing per-user metrics (ratings >= 20)...")
    metrics = []
    for user_id, count in user_count.items():
        if count < 20:
            continue
        total = user_sum[user_id]
        total_sq = user_sq[user_id]
        mean = total / count
        variance = (total_sq / count) - (mean * mean)
        metrics.append({
            'user_id': user_id,
            'ratings_count': count,
            'rating_variance': variance,
            'genre_count': len(user_genres[user_id]),
        })

    print(f" -> Users with >=20 ratings: {len(metrics):,}")

    print("Writing metrics to collection 'user_metrics'...")
    db['user_metrics'].drop()
    for batch in chunked(metrics, INSERT_BATCH):
        db['user_metrics'].insert_many(batch)

    connector.close_connection()
    print("Done.")


if __name__ == '__main__':
    main()
