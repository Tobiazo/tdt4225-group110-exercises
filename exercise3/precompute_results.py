from typing import Dict, List, Tuple

from DbConnector import DbConnector
from pipelines import (
    task1,
    task2,
    task3,
    task4,
    task5,
    task6,
    task7,
    task8,
    task9,
    task10,
)


def _write_collection(db, name: str, documents: List[Dict]) -> None:
    """Replace the contents of a collection with the supplied documents."""
    collection = db[name]
    collection.delete_many({})
    if documents:
        collection.insert_many(documents)
    print(f"{name}: stored {len(documents)} documents")


def main():
    connector = DbConnector()
    db = connector.db

    # Simple list results
    task_map: List[Tuple[str, callable]] = [
        ("res_task1", task1),
        ("res_task2", task2),
        ("res_task3", task3),
        ("res_task4", task4),
        ("res_task5", task5),
        ("res_task6", task6),
        ("res_task7", task7),
        ("res_task8", task8),
        ("res_task9", task9),
    ]

    for collection_name, func in task_map:
        results = func(db)
        _write_collection(db, collection_name, results)

    # Task 10 returns two lists
    metrics = task10(db)
    _write_collection(db, "res_task10_top_diverse", metrics.get("top_diverse", []))
    _write_collection(db, "res_task10_top_variance", metrics.get("top_variance", []))

    connector.close_connection()


if __name__ == "__main__":
    main()
