# MongoDB Query Results - Tasks 4-7
**Assignment 3 - TDT4225**  
**Date:** October 22, 2025

---

## Task 4: Top 20 Movies with Highest Average Rating

### Query Description
Find the 20 movies with the highest average rating (minimum 100 ratings to ensure statistical significance).

### MongoDB Aggregation Pipeline
```javascript
db.ratings.aggregate([
    // Group ratings by movielens_id and calculate average
    {
        $group: {
            _id: "$movielens_id",
            avg_rating: { $avg: "$rating" },
            rating_count: { $sum: 1 }
        }
    },
    // Only include movies with at least 100 ratings to avoid outliers
    {
        $match: {
            rating_count: { $gte: 100 }
        }
    },
    // Sort by average rating descending
    {
        $sort: { avg_rating: -1 }
    },
    // Limit to top 20
    {
        $limit: 20
    },
    // Lookup links to get TMDB ID
    {
        $lookup: {
            from: "links",
            localField: "_id",
            foreignField: "movielens_id",
            as: "link_info"
        }
    },
    // Unwind the link info
    {
        $unwind: {
            path: "$link_info",
            preserveNullAndEmptyArrays: true
        }
    },
    // Lookup movie details using TMDB ID
    {
        $lookup: {
            from: "movies",
            localField: "link_info.tmdb_id",
            foreignField: "movie_id",
            as: "movie_info"
        }
    },
    // Unwind the movie info
    {
        $unwind: {
            path: "$movie_info",
            preserveNullAndEmptyArrays: true
        }
    },
    // Project only needed fields
    {
        $project: {
            _id: 0,
            movielens_id: "$_id",
            title: { $ifNull: ["$movie_info.title", "Unknown Movie"] },
            avg_rating: 1,
            rating_count: 1
        }
    }
])
```

### Results

| Rank | Movie Title | Avg Rating | Total Ratings |
|------|------------|------------|---------------|
| 1 | Planet Earth | 4.479 | 754 |
| 2 | The Shawshank Redemption | 4.429 | 91,082 |
| 3 | Band of Brothers | 4.394 | 284 |
| 4 | The Godfather | 4.340 | 57,070 |
| 5 | The Usual Suspects | 4.300 | 59,271 |
| 6 | Unknown Movie | 4.272 | 197 |
| 7 | Schindler's List | 4.267 | 67,662 |
| 8 | The Godfather: Part II | 4.263 | 36,679 |
| 9 | Seven Samurai | 4.255 | 13,994 |
| 10 | Rear Window | 4.233 | 21,335 |
| 11 | 12 Angry Men | 4.231 | 16,896 |
| 12 | Fight Club | 4.231 | 60,024 |
| 13 | One Flew Over the Cuckoo's Nest | 4.229 | 40,103 |
| 14 | Whiplash | 4.227 | 183 |
| 15 | Over the Garden Wall | 4.220 | 157 |
| 16 | The Blue Planet | 4.218 | 273 |
| 17 | Casablanca | 4.214 | 30,043 |
| 18 | Dr. Strangelove or: How I Learned to Stop Worrying and Love the Bomb | 4.213 | 28,280 |
| 19 | The Third Man | 4.209 | 7,676 |
| 20 | North by Northwest | 4.205 | 19,013 |

**Total movies found:** 20

### Analysis
- **The Shawshank Redemption** leads with an impressive 4.429 average rating across 91,082 ratings, making it both highly rated and widely watched.
- Classic films dominate the top 20, with movies like **The Godfather**, **Casablanca**, and **Seven Samurai** showing timeless appeal.
- Documentary series like **Planet Earth** and **Band of Brothers** achieve the highest ratings but with fewer total votes.

---

## Task 5: Top 20 Most Active Users

### Query Description
Find the 20 users who have given the most ratings in the dataset.

### MongoDB Aggregation Pipeline
```javascript
db.ratings.aggregate([
    // Group by user_id and count ratings
    {
        $group: {
            _id: "$user_id",
            rating_count: { $sum: 1 }
        }
    },
    // Sort by rating count descending
    {
        $sort: { rating_count: -1 }
    },
    // Limit to top 20
    {
        $limit: 20
    },
    // Project for display
    {
        $project: {
            _id: 0,
            user_id: "$_id",
            rating_count: 1
        }
    }
])
```

### Results

| Rank | User ID | Number of Ratings |
|------|---------|-------------------|
| 1 | 45811 | 18,276 |
| 2 | 8659 | 9,279 |
| 3 | 270123 | 7,638 |
| 4 | 179792 | 7,515 |
| 5 | 228291 | 7,410 |
| 6 | 243443 | 6,320 |
| 7 | 98415 | 6,094 |
| 8 | 229879 | 6,024 |
| 9 | 98787 | 5,814 |
| 10 | 172224 | 5,701 |
| 11 | 230417 | 5,619 |
| 12 | 70648 | 5,356 |
| 13 | 194690 | 5,206 |
| 14 | 107720 | 5,169 |
| 15 | 24025 | 4,946 |
| 16 | 165352 | 4,921 |
| 17 | 243331 | 4,834 |
| 18 | 101276 | 4,834 |
| 19 | 74275 | 4,815 |
| 20 | 41190 | 4,785 |

**Total users found:** 20

### Analysis
- User **45811** is by far the most prolific reviewer with **18,276 ratings** - nearly double the second place.
- The top 20 users have all rated between 4,785 and 18,276 movies, showing extremely high engagement.
- These power users represent a small fraction of the total user base but contribute significantly to the dataset's richness.

---

## Task 6: Top 10 Movies with Most Ratings

### Query Description
Find the 10 movies that have received the most ratings from users.

### MongoDB Aggregation Pipeline
```javascript
db.ratings.aggregate([
    // Group by movielens_id and count ratings
    {
        $group: {
            _id: "$movielens_id",
            rating_count: { $sum: 1 }
        }
    },
    // Sort by rating count descending
    {
        $sort: { rating_count: -1 }
    },
    // Limit to top 10
    {
        $limit: 10
    },
    // Lookup links to get TMDB ID
    {
        $lookup: {
            from: "links",
            localField: "_id",
            foreignField: "movielens_id",
            as: "link_info"
        }
    },
    // Unwind the link info
    {
        $unwind: {
            path: "$link_info",
            preserveNullAndEmptyArrays: true
        }
    },
    // Lookup movie details using TMDB ID
    {
        $lookup: {
            from: "movies",
            localField: "link_info.tmdb_id",
            foreignField: "movie_id",
            as: "movie_info"
        }
    },
    // Unwind the movie info
    {
        $unwind: {
            path: "$movie_info",
            preserveNullAndEmptyArrays: true
        }
    },
    // Project only needed fields
    {
        $project: {
            _id: 0,
            movielens_id: "$_id",
            title: { $ifNull: ["$movie_info.title", "Unknown Movie"] },
            rating_count: 1
        }
    }
])
```

### Results

| Rank | Movie Title | Number of Ratings |
|------|-------------|-------------------|
| 1 | Forrest Gump | 91,921 |
| 2 | The Shawshank Redemption | 91,082 |
| 3 | Pulp Fiction | 87,901 |
| 4 | The Silence of the Lambs | 84,078 |
| 5 | The Matrix | 77,960 |
| 6 | Star Wars | 77,045 |
| 7 | Jurassic Park | 74,355 |
| 8 | Schindler's List | 67,662 |
| 9 | Braveheart | 66,512 |
| 10 | Toy Story | 66,008 |

**Total movies found:** 10

### Analysis
- **Forrest Gump** edges out **The Shawshank Redemption** by just 839 ratings for the most-rated movie.
- All top 10 movies are major blockbusters or critically acclaimed films from the 1990s.
- These movies represent cultural touchstones that have broad appeal across demographics.
- The top 10 movies all have over 66,000 ratings each, showing remarkable popularity.

---

## Task 7: Movies from 2000 with "love" in Overview (Text Search)

### Query Description
Use MongoDB text search to find all movies released in the year 2000 that contain the word "love" in their overview field.

### MongoDB Query
```javascript
db.movies.find(
    {
        $text: { $search: "love" },
        year: 2000
    },
    {
        title: 1,
        overview: 1,
        year: 1,
        score: { $meta: "textScore" }
    }
).sort([
    { score: { $meta: "textScore" } }
])
```

**Note:** This query requires a text index on the `overview` and `tagline` fields:
```javascript
db.movies.createIndex({ overview: "text", tagline: "text" })
```

### Results Summary

**Total movies found:** 128 movies from year 2000 containing "love" in their overview.

#### Top 20 Results (by Text Score)

| Rank | Movie Title | Text Score | Overview Preview |
|------|-------------|------------|------------------|
| 1 | Innocence | 1.72 | After more than forty years apart, Andreas and Claire embark on an affair as reckless and intense as when they were young lovers... |
| 2 | Love Stories | 1.65 | In India, open romance is forbidden, as is showing affection in public. A college principal named Narayan is a strong believer... |
| 3 | Disappearing Acts | 1.42 | Zora Banks is a school teacher and aspiring singer hoping to become a successful star while taking a break from heartache... |
| 4 | Born Romantic | 1.41 | In modern-day London, three men and three women meet and fall in love during one crazy weekend... |
| 5 | Waking the Dead | 1.21 | A congressional candidate questions his sanity after seeing the love of his life, presumed dead, suddenly emerge. |
| 6 | It Had to Be You | 1.16 | Two strangers meet and fall in love during the weekend that they are planning their respective weddings. |
| 7 | Love & Basketball | 1.13 | A young African-American couple navigates the tricky paths of romance and athletics in this drama. |
| 8 | Bounce | 1.10 | A man switches plane tickets with another man who dies in that plane in a crash. The man falls in love with the deceased one's wife. |
| 9 | Keeping the Faith | 1.09 | Best friends since they were kids, Rabbi Jacob Schram and Father Brian Finn are dynamic and popular young men living and working... |
| 10 | The Luzhin Defence | 1.08 | Based upon the novel by Vladimir Nabokov, a chess grandmaster travels to Italy in the 1920s to play in a tournament and falls in love. |
| 11 | 27 Missing Kisses | 1.07 | A young woman's passion has a remarkable effect on a Russian village in this comedy-drama with fantasy elements. |
| 12 | Less Is More | 1.03 | Carlos has always dreamed about being an actor; he is 18 years old and is working with his best friend... |
| 13 | Bootmen | 1.01 | Sean Odkin loves to dance much to his fathers distain. When the woman he loves cannot return his love Sean goes in search... |
| 14 | Love's Labour's Lost | 1.00 | An update of the classic Shakespeare story, director Kenneth Branagh shot this movie like a classic 30s musical... |
| 15 | Pukar | 0.98 | Major Jaidev Rajvansh and his fellow officer Hussein manage to rescue a leading politician as well as capture his kidnapper... |
| 16 | Autumn in New York | 0.96 | Autumn in New York follows the sexual exploits of Will Keane - New York restaurateur, infamous verging-on-50 playboy... |
| 17 | The Flintstones in Viva Rock Vegas | 0.95 | The Flintstones are at it again. The Flintstones and the Rubbles head for Rock Vegas with Fred hoping to court the lovely Wilma. |
| 18 | Badal | 0.80 | Badal is a victim of the 1984 riots, brought up by a terrorist. Badal aims to kill the treacherous police officer... |
| 19 | Dhadkan | 0.79 | Dhadkan is about Anjali who is a girl that hails from an extremely rich and influential family... |
| 20 | Tears of the Black Tiger | 0.78 | A homage and parody of 1950s and 1960s Thai romantic melodramas and action films. Dum, the son of a peasant falls in love... |

#### Notable Mentions from Full Results:
- **In the Mood for Love** (Text Score: 0.52) - A critically acclaimed romantic drama
- **Love & Sex** (Text Score: 0.52)
- **Cast Away** (Text Score: 0.52) - Features a love subplot
- **High Fidelity** (Text Score: 0.56) - Comedy about love and relationships
- **Almost Famous** (Text Score: 0.52)
- **Meet the Parents** (Text Score: 0.60)

### Analysis
- MongoDB's text search successfully identified 128 movies from year 2000 containing "love" in their overviews.
- Text scores range from 1.72 (highest relevance) to 0.51 (still relevant but fewer/less prominent mentions).
- Movies with "love" explicitly in their titles naturally score higher (e.g., "Love Stories", "Love & Basketball").
- The year 2000 produced a diverse range of romantic films spanning multiple cultures (Indian, Thai, French, American).
- Text search effectively ranks results by relevance based on term frequency and position.

---

## Technical Implementation Notes

### Database Schema
The queries leverage three main collections:
1. **movies** - Contains movie metadata (title, overview, year, etc.)
2. **ratings** - Contains user ratings with `movielens_id` references
3. **links** - Maps `movielens_id` to `tmdb_id` for joining ratings with movies

### Join Strategy
Tasks 4 and 6 require joining three collections:
```
ratings → links (via movielens_id) → movies (via tmdb_id)
```

This ensures accurate movie title retrieval for rating aggregations.

### Indexes Used
- Text index on `movies.overview` and `movies.tagline` (for Task 7)
- Implicit indexes on `_id` fields for lookups
- Compound indexes would improve performance on large aggregations

### Performance Considerations
- Task 4 & 6 queries process ~26 million rating documents
- Task 7 text search is highly optimized with the text index
- Aggregation pipelines use `$lookup` which can be expensive at scale
- Consider adding indexes on frequently joined fields for production use

---

## Summary Statistics

### Dataset Overview
- **Total Movies:** 45,433
- **Total Ratings:** 26,024,289
- **Total Users:** ~270,000
- **Average Ratings per Movie:** ~573
- **Most Active User Ratings:** 18,276
- **Highest Average Rating:** 4.479 (Planet Earth)
- **Most Rated Movie:** Forrest Gump (91,921 ratings)

### Query Execution
All queries executed successfully using MongoDB aggregation pipelines and text search features, demonstrating:
- Complex multi-collection joins
- Text search capabilities
- Aggregation functions (average, sum, count)
- Sorting and limiting results
- Data enrichment through lookups

---

**Generated:** October 22, 2025  
**Database:** MongoDB 7.0  
**Dataset:** The Movies Dataset (Kaggle)  
**Assignment:** TDT4225 Exercise 3
