pipeline1 = [
    {"$unwind": "$crew_list"},
    {"$match": {"crew_list.job": "Director"}},
    {
        "$lookup": {
            "from": "movies",
            "localField": "movie_id",
            "foreignField": "movie_id",
            "as": "movie_info"
        }
    },
    {"$unwind": "$movie_info"},
    {
        "$group": {
            "_id": "$crew_list.name",
            "movie_count": {"$sum": 1},
            "revenues": {"$push": "$movie_info.revenue"},
            "avg_vote": {"$avg": "$movie_info.vote_average"}
        }
    },
    {"$match": {"movie_count": {"$gte": 5}}},
    {
        "$set": {
            "revenues_sorted": {"$sortArray": {"input": "$revenues", "sortBy": 1}},
            "n": {"$size": "$revenues"},
            "mid_index": {"$divide": [{"$size": "$revenues"}, 2]}
        }
    },
    {
        "$set": {
            "median_revenue": {
                "$cond": [
                    {"$eq": [{"$mod": ["$n", 2]}, 1]},
                    {
                        "$arrayElemAt": [
                            "$revenues_sorted",
                            {"$floor": "$mid_index"}
                        ]
                    },
                    {
                        "$avg": [
                            {
                                "$arrayElemAt": [
                                    "$revenues_sorted",
                                    {"$subtract": ["$mid_index", 1]}
                                ]
                            },
                            {
                                "$arrayElemAt": [
                                    "$revenues_sorted",
                                    "$mid_index"
                                ]
                            }
                        ]
                    }
                ]
            }
        }
    },
    {"$sort": {"median_revenue": -1}},
    {"$limit": 10},
    {
    "$project": {
        "_id": 0,
        "director": "$_id",
        "movie_count": 1,
        "median_revenue": {"$round": ["$median_revenue", 0]},
        "mean_vote_average": {"$round": ["$avg_vote", 2]}}
    }
]

pipeline2 = [
    {"$unwind": "$cast_list"},
    {"$match": {"cast_list.name": {"$ne": None, "$ne": ""}}},
    {
        "$group": {
            "_id": "$movie_id",
            "actors": {"$addToSet": "$cast_list.name"}
        }
    },
    {
        "$lookup": {
            "from": "movies",
            "localField": "_id",
            "foreignField": "movie_id",
            "as": "movie_info"
        }
    },
    {"$unwind": "$movie_info"},
    {"$set": {"vote_average": "$movie_info.vote_average"}},
    {
        "$project": {
            "vote_average": 1,
            "pairs": {
                "$function": {
                    "body": """
                        function(actors) {
                            let result = [];
                            actors.sort();
                            for (let i = 0; i < actors.length; i++) {
                                for (let j = i + 1; j < actors.length; j++) {
                                    result.push([actors[i], actors[j]]);
                                }
                            }
                            return result;
                        }
                    """,
                    "args": ["$actors"],
                    "lang": "js"
                }
            }
        }
    },
    {"$unwind": "$pairs"},
    {
        "$group": {
            "_id": {"actor1": {"$arrayElemAt": ["$pairs", 0]},
                    "actor2": {"$arrayElemAt": ["$pairs", 1]}},
            "co_appearances": {"$sum": 1},
            "avg_vote_average": {"$avg": "$vote_average"}
        }
    },
    {"$match": {"co_appearances": {"$gte": 3}}},
    {"$sort": {"co_appearances": -1, "avg_vote_average": -1}},
    {
        "$project": {
            "_id": 0,
            "actor_1": "$_id.actor1",
            "actor_2": "$_id.actor2",
            "co_appearances": 1,
            "vote_average": {"$round": ["$avg_vote_average", 2]}
        }
    },
    {"$limit": 25}
]

pipeline3 = [
    {"$unwind": "$cast_list"},
    
    {"$lookup": {
        "from": "movies",
        "localField": "movie_id",
        "foreignField": "movie_id",
        "as": "movie"
    }},
    {"$unwind": "$movie"},
    {"$unwind": "$movie.genres_list"},
    {"$group": {
        "_id": "$cast_list.name",
        "genres": {"$addToSet": "$movie.genres_list"}, 
        "movie_count": {"$sum": 1}
    }},
    {"$match": {"movie_count": {"$gte": 10}}},
    {"$project": {
        "_id": 0,
        "actor": "$_id",
        "movie_count": 1,
        "genre_breadth": {"$size": "$genres"},
        "example_genres": {"$slice": ["$genres", 5]}
    }},
    {"$sort": {"genre_breadth": -1}},
    {"$limit": 10}
]

pipeline4 = [
    {"$match": {"belongs_to_collection_dict.name": {"$ne": None}}},
    {"$group": {
        "_id": "$belongs_to_collection_dict.name",
        "movie_count": {"$sum": 1},
        "total_revenue": {"$sum": "$revenue"},
        "vote_avgs": {"$push": "$vote_average"}, # Array of vote averages
        "dates": {"$push": "$release_date"}
    }},
    {"$match": {"movie_count": {"$gte": 3}}},
    {"$project": {
        "_id": 0,
        "collection_name": "$_id",
        "movie_count": 1,
        "total_revenue": 1,
        "median_vote_average": {"$median": {"input": "$vote_avgs", "method": "approximate"}},
        "earliest_release": {"$min": "$dates"},
        "latest_release": {"$max": "$dates"}
    }},
    {"$sort": {"total_revenue": -1}},
    {"$limit": 10}
]

pipeline5 = [
    {
        "$match": {
            "year": {"$type": "number"},
            "genres_list": {"$exists": True, "$ne": []},
            "runtime": {"$type": "number", "$ne": None}
        }
    },
    {
        "$addFields": {
            "decade": {
                "$concat": [
                    {
                        "$toString": {
                            "$multiply": [
                                {"$floor": {"$divide": ["$year", 10]}},
                                10
                            ]
                        }
                    },
                    "s"
                ]
            },
            "primary_genre": {"$arrayElemAt": ["$genres_list", 0]}
        }
    },
    {
        "$group": {
            "_id": {"decade": "$decade", "primary_genre": "$primary_genre"},
            "runtimes": {"$push": "$runtime"},
            "movie_count": {"$sum": 1}
        }
    },
    {
        "$set": {
            "runtimes_sorted": {"$sortArray": {"input": "$runtimes", "sortBy": 1}},
            "median_index": {"$floor": {"$divide": [{"$size": "$runtimes"}, 2]}}
        }
    },
    {
        "$set": {
            "median_runtime": {"$arrayElemAt": ["$runtimes_sorted", "$median_index"]}
        }
    },
    {
        "$project": {
            "_id": 0,
            "decade": "$_id.decade",
            "primary_genre": "$_id.primary_genre",
            "median_runtime": 1,
            "movie_count": 1
        }
    },
    {
        "$sort": {"decade": 1, "median_runtime": -1}
    }
]

pipeline6 = [
    {"$unwind": "$cast_list"},
    {"$match": {"cast_list.gender": {"$in": [1, 2]}}},
    {"$project": {
        "movie_id": 1,
        "gender": "$cast_list.gender",
        "order": "$cast_list.order"
    }},
    {"$match": {"order": {"$lte": 4}}}, 
    {"$group": {
        "_id": "$movie_id",
        "female_count": {"$sum": {"$cond": [{"$eq": ["$gender", 1]}, 1, 0]}},
        "total_count": {"$sum": 1}
    }},
    {"$project": {"female_ratio": {"$divide": ["$female_count", "$total_count"]}}},
    {"$lookup": {
        "from": "movies",
        "localField": "_id",
        "foreignField": "movie_id",
        "as": "movie"
    }},
    {"$unwind": "$movie"},
    {"$match": {"movie.year": {"$type": "number"}}},

    {"$project": {
        "female_ratio": 1,
        "decade": {"$multiply": [{"$floor": {"$divide": ["$movie.year", 10]}}, 10]}
    }},
    {"$group": {
        "_id": "$decade",
        "avg_female_ratio": {"$avg": "$female_ratio"},
        "movie_count": {"$sum": 1}
    }},
    {"$sort": {"avg_female_ratio": -1}},
    {"$project": {
        "_id": 0,
        "decade": "$_id",
        "movie_count": 1,
        "avg_female_ratio": {"$round": ["$avg_female_ratio", 3]}
    }}
]


pipeline7 = [
    {"$match": {
        "$text": { "$search": "noir \"neo-noir\" \"neo noir\"" },
        "vote_count": {"$gte": 50}
    }},
    {"$project": {"title": 1, "year": 1, "vote_average": 1, "vote_count": 1}},
    {"$sort": {"vote_average": -1}},
    {"$limit": 20}
]

pipeline8 = [   
    {"$lookup": {
        "from": "movies",
        "localField": "movie_id",
        "foreignField": "movie_id",
        "as": "movie"
    }},
    {"$unwind": "$movie"},
    {"$match": {"movie.vote_count": {"$gte": 100}}},
    {"$unwind": "$crew_list"},
    {"$match": {"crew_list.job": "Director"}},
    {"$unwind": "$cast_list"},
    {
        "$group": {
            "_id": {"director": "$crew_list.name", "actor": "$cast_list.name"},
            "movies": {"$addToSet": "$movie.title"},
            "avg_vote": {"$avg": "$movie.vote_average"},
            "mean_revenue": {"$avg": "$movie.revenue"}
        }
    },
    {
        "$set": {
            "count": {"$size": "$movies"}
        }
    },
    {"$match": {"count": {"$gte": 3}}},
    {"$sort": {"avg_vote": -1}},
    {"$limit": 20},
    {
        "$project": {
            "_id": 0,
            "director_actor_pair": {
                "$concat": ["$_id.director", " – ", "$_id.actor"]
            },
            "count": 1,
            "avg_vote": {"$round": ["$avg_vote", 2]},
            "mean_revenue": {"$round": ["$mean_revenue", 0]},
            "movies": 1
        }
    }
]

pipeline9 = [
    {
        "$match": {
            "original_language": {"$ne": "en"},
            "$or": [
                {"production_countries_list": "United States of America"}
            ]
        }
    },
    {
        "$group": {
            "_id": "$original_language",
            "count": {"$sum": 1},
            "example_title": {"$first": "$title"}
        }
    },
    {"$sort": {"count": -1}},
    {"$limit": 10},
    {
        "$project": {
            "_id": 0,
            "language": "$_id",
            "count": 1,
            "example_title": 1
        }
    }
]

pipeline10_helper =  [
    {"$group": {"_id": "$user_id", "rating_count": {"$sum": 1}}},
    {"$match": {"rating_count": {"$gte": 20}}},
    {"$project": {"_id": 1}}]

def pipeline10(user_ids):
    return [
        {"$match": {"user_id": {"$in": user_ids}}},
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