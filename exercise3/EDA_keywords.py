import pandas as pd
import ast
from collections import Counter

df = pd.read_csv("movies/keywords.csv")

keyword_counter = Counter()
for kw_list_str in df["keywords"]:
    if pd.isna(kw_list_str) or kw_list_str.strip() == "":
        continue
    try:
        kw_list = ast.literal_eval(kw_list_str)

        movie_keywords = {kw["name"].strip().lower() for kw in kw_list if "name" in kw}
        keyword_counter.update(movie_keywords)
    except (ValueError, SyntaxError):
        continue

print(f"Total unique keywords: {len(keyword_counter)}")
print(f"\nTop 20 most common keywords:\n")
for kw, count in keyword_counter.most_common(25):
    print(f"{kw:<30}  {count}")
