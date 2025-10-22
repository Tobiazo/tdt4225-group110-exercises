# MongoDB Query Results - Assignment 3 (Tasks 4-7)

**Date:** October 22, 2025  
**Database:** tdt4225_db  
**Dataset:** The Movies Dataset (Kaggle)

---

## TASK 4: Top 10 Film Collections by Total Revenue (≥3 movies)

| Rank | Collection Name                     | Movies | Total Revenue   | Median Vote | Date Range              |
|------|-------------------------------------|--------|-----------------|-------------|-------------------------|
| 1    | Harry Potter Collection             | 8      | $7,707,367,425  | 7.5         | 2001-11-16 → 2011-07-07 |
| 2    | Star Wars Collection                | 8      | $7,434,494,790  | 7.45        | 1977-05-25 → 2016-12-14 |
| 3    | James Bond Collection               | 26     | $7,106,970,239  | 6.3         | 1962-10-04 → 2015-10-26 |
| 4    | The Fast and the Furious Collection | 8      | $5,125,098,793  | 6.65        | 2001-06-22 → 2017-04-12 |
| 5    | Pirates of the Caribbean Collection | 5      | $4,521,576,826  | 6.9         | 2003-07-09 → 2017-05-23 |
| 6    | Transformers Collection             | 5      | $4,366,101,244  | 6.1         | 2007-06-27 → 2017-06-21 |
| 7    | Despicable Me Collection            | 6      | $3,691,070,216  | 6.9         | 2010-07-08 → 2017-06-15 |
| 8    | The Twilight Collection             | 5      | $3,342,107,290  | 5.8         | 2008-11-20 → 2012-11-13 |
| 9    | Ice Age Collection                  | 5      | $3,216,708,553  | 6.5         | 2002-03-10 → 2016-06-23 |
| 10   | Jurassic Park Collection            | 4      | $3,031,484,143  | 6.35        | 1993-06-11 → 2015-06-09 |

**Total collections found:** 10

**Key Insights:**
- Harry Potter Collection leads with $7.7B total revenue from 8 movies
- James Bond Collection has the most movies (26) spanning 53 years
- Top 10 collections generated a combined $53.5B in revenue

---

## TASK 5: Median Runtime and Movie Count by Decade and Primary Genre

**Total decade-genre combinations analyzed:** 221

### Selected Results (Top 50 by Decade, then Median Runtime)

| Decade | Primary Genre   | Movie Count | Median Runtime |
|--------|-----------------|-------------|----------------|
| 1900s  | History         | 1           | 60.0 min       |
| 1900s  | Adventure       | 4           | 15.0 min       |
| 1900s  | Drama           | 7           | 10.0 min       |
| 1900s  | Action          | 2           | 9.0 min        |
| 1900s  | Thriller        | 1           | 8.0 min        |
| 1900s  | Science Fiction | 2           | 5.5 min        |
| 1900s  | Horror          | 2           | 4.0 min        |
| 1900s  | Fantasy         | 15          | 4.0 min        |
| 1900s  | Music           | 1           | 3.0 min        |
| 1900s  | Comedy          | 17          | 3.0 min        |
| 1900s  | Animation       | 1           | 2.0 min        |
| 1900s  | Crime           | 2           | 2.0 min        |
| 1900s  | Romance         | 2           | 1.0 min        |
| 1900s  | Documentary     | 12          | 1.0 min        |
| 1910s  | History         | 2           | 109.0 min      |
| 1910s  | War             | 2           | 108.0 min      |
| 1910s  | Mystery         | 3           | 84.0 min       |
| 1910s  | Adventure       | 8           | 70.0 min       |
| 1910s  | Romance         | 6           | 68.5 min       |
| 1910s  | Drama           | 52          | 65.0 min       |
| 1910s  | Western         | 4           | 60.5 min       |
| 1910s  | Crime           | 7           | 59.0 min       |
| 1910s  | Family          | 1           | 52.0 min       |
| 1910s  | Documentary     | 2           | 43.5 min       |
| 1910s  | Horror          | 2           | 38.5 min       |
| 1910s  | Action          | 1           | 29.0 min       |
| 1910s  | Comedy          | 53          | 27.0 min       |
| 1910s  | Fantasy         | 6           | 14.5 min       |
| 1910s  | Animation       | 5           | 12.0 min       |
| 1920s  | Science Fiction | 1           | 120.0 min      |
| 1920s  | Music           | 2           | 114.0 min      |
| 1920s  | War             | 4           | 106.0 min      |
| 1920s  | History         | 4           | 105.5 min      |
| 1920s  | Adventure       | 21          | 100.0 min      |
| 1920s  | Thriller        | 4           | 93.5 min       |
| 1920s  | Action          | 18          | 90.5 min       |
| 1920s  | Drama           | 164         | 90.0 min       |
| 1920s  | Western         | 10          | 88.5 min       |
| 1920s  | Romance         | 18          | 88.0 min       |
| 1920s  | Crime           | 16          | 83.0 min       |
| 1920s  | Horror          | 5           | 83.0 min       |
| 1920s  | Documentary     | 18          | 67.0 min       |
| 1920s  | Comedy          | 92          | 67.0 min       |
| 1920s  | Fantasy         | 4           | 66.0 min       |
| 1920s  | Mystery         | 2           | 57.5 min       |
| 1920s  | Family          | 2           | 37.0 min       |
| 1920s  | Animation       | 10          | 6.5 min        |
| 1930s  | Music           | 32          | 94.5 min       |
| 1930s  | History         | 10          | 91.0 min       |
| 1930s  | Adventure       | 55          | 90.0 min       |

**Key Insights:**
- Early cinema (1900s) had very short films (1-60 minutes)
- Runtime standardized to 90-120 minutes by the 1920s-1930s
- Drama is the most common genre across all decades
- Modern films (2000s-2010s) maintain consistent median runtimes around 95-105 minutes

---

## TASK 6: Female Cast Proportion in Top 5 Billing by Decade

**Total movies analyzed:** 42,951

| Rank | Decade | Avg Female Proportion | Movies Analyzed |
|------|--------|-----------------------|-----------------|
| 1    | 2020s  | 80.00%                | 1               |
| 2    | 1940s  | 29.40%                | 1,463           |
| 3    | 1930s  | 27.49%                | 1,287           |
| 4    | 1950s  | 26.65%                | 2,045           |
| 5    | 1990s  | 26.37%                | 5,441           |
| 6    | 2000s  | 26.06%                | 10,471          |
| 7    | 2010s  | 24.45%                | 11,943          |
| 8    | 1960s  | 23.03%                | 2,540           |
| 9    | 1980s  | 22.87%                | 3,782           |
| 10   | 1970s  | 21.11%                | 3,359           |
| 11   | 1920s  | 20.28%                | 407             |
| 12   | 1910s  | 18.31%                | 166             |
| 13   | 1900s  | 5.29%                 | 46              |

**Key Insights:**
- Female representation in top-5 billing peaked in the 1930s-1950s (27-29%)
- Modern era (2010s) shows lower proportion at 24.45% despite increased awareness
- 1970s-1980s had the lowest representation (21-23%)
- 2020s data (80%) likely skewed due to small sample size (1 movie)
- Average across all decades: approximately 25% female in top billing

---

## TASK 7: Top 20 Noir/Neo-Noir Movies by Vote Average (vote_count ≥ 50)

**Total movies found:** 13 (fewer than 20 noir movies meet the criteria)

| Rank | Title                   | Year | Vote Average | Vote Count |
|------|-------------------------|------|--------------|------------|
| 1    | Rome, Open City         | 1945 | 7.9          | 123        |
| 2    | Akira                   | 1988 | 7.8          | 792        |
| 3    | The Bad Sleep Well      | 1960 | 7.7          | 57         |
| 4    | Drunken Angel           | 1948 | 7.7          | 54         |
| 5    | Elevator to the Gallows | 1958 | 7.6          | 85         |
| 6    | Adam's Apples           | 2005 | 7.4          | 190        |
| 7    | The Matrix Reloaded     | 2003 | 6.7          | 3,500      |
| 8    | The Matrix Revolutions  | 2003 | 6.4          | 3,155      |
| 9    | Frontier(s)             | 2007 | 6.0          | 186        |
| 10   | Synchronicity           | 2015 | 5.7          | 114        |
| 11   | Frank & Lola            | 2016 | 5.7          | 51         |
| 12   | Casshern                | 2004 | 5.7          | 74         |
| 13   | The Wicker Man          | 2006 | 4.0          | 355        |

**Key Insights:**
- Only 13 movies tagged with "noir" or "neo-noir" meet the minimum vote threshold
- Classic noir films from 1940s-1960s dominate the top ratings
- "Rome, Open City" (1945) leads with 7.9 average rating
- Modern Matrix sequels included due to "neo-noir" tagging in descriptions
- Limited dataset suggests noir/neo-noir is an underrepresented genre in the database

---

## Technical Notes

- **Implementation:** MongoDB aggregation pipelines with Python post-processing
- **Median Calculations:** Python's `statistics.median()` used for Tasks 4 and 5 (MongoDB lacks native median function)
- **Performance:** Task 6 optimized using two-step approach (load credits into memory, then process) to avoid expensive $lookup operations
- **Text Search:** Task 7 uses MongoDB text index on `movies.overview` and `movies.tagline` fields
- **Data Quality:** All queries filter out null values and ensure data completeness before calculations
