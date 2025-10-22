import pandas as pd

links = pd.read_csv("movies/links_small.csv")

missing_tmdb = links["tmdbId"].isna().sum()
missing_imdb = links["imdbId"].isna().sum()
duplicates = links.duplicated(subset="tmdbId").sum()

print(f"Missing TMDB IDs: {missing_tmdb}")
print(f"Missing IMDb IDs: {missing_imdb}")
print(f"Duplicate TMDB IDs: {duplicates}")

coverage = links["tmdbId"].notna().mean() * 100
print(f"Coverage of MovieLens movies with TMDB links: {coverage:.2f}%")

# Find duplicates by imdbId
dupes = links[links["imdbId"].duplicated(keep=False)].sort_values("imdbId")
print("\nDuplicate IMDb IDs:")
print(dupes.head())

# Find first row with missing TMDB or IMDb ID
missing_link_row = links[links["tmdbId"].isna() | links["imdbId"].isna()]

if not missing_link_row.empty:
    print("\nFirst missing link row:")
    print(missing_link_row.head(1))
else:
    print("\nNo missing TMDB or IMDb links found!")
