from collections import defaultdict
from datetime import timedelta
from DbConnector_Docker import DbConnector
from tabulate import tabulate
from haversine import haversine, Unit
import pandas as pd
import numpy as np

class PortoTasks:
    def __init__(self):
        self.connection = DbConnector()
        self.db_connection = self.connection.db_connection
        self.cursor = self.connection.cursor


    def fetch_as_dataframe(self, query):
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        df = pd.DataFrame(rows, columns=[desc[0] for desc in self.cursor.description])
        return df

    def task1(self):
        print("Task 1: How many taxis, trips, and total GPS points are there?")
        query = """
        SELECT
            COUNT(DISTINCT t.taxi_id) AS Taxis,
            COUNT(t.trip_id) AS Trips,
            COUNT(p.position_id) AS Positions
        FROM trips t
        LEFT JOIN positions p ON t.trip_id = p.trip_id;
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows
    
    def task2(self):
        print("Task 2: What is the average number of trips per taxi?")
        query = """
        SELECT 
            COUNT(DISTINCT trip_id) / COUNT(DISTINCT taxi_id) AS TripsPerTaxi
        FROM trips;
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows
    
    def task3(self):
        print("Task 3: List the top 20 taxis with the most trips")
        query = """
        SELECT 
            taxi_id,
            COUNT(*) AS TripAmount
        FROM trips
        GROUP BY taxi_id
        ORDER BY TripAmount DESC
        LIMIT 20;

        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows
    
    def task4a(self):
        print("Task 4a: What is the most used call type per taxi?")
        query = """
        SELECT taxi_id, call_type, num_trips
        FROM (
        SELECT 
            taxi_id,
            call_type,
        COUNT(*) AS num_trips,
        ROW_NUMBER() OVER (PARTITION BY taxi_id ORDER BY COUNT(*) DESC) AS rn
        FROM trips
        GROUP BY taxi_id, call_type) ranked
        WHERE rn = 1
        Limit 25;

        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows


    def task4b(self):
        print("""Task 4b: Memory-conscious calculation of average trip duration, distance,
                and share of trips in time bands: 00–06, 06–12, 12–18, 18–24""")

        # Fetch all trips with start/end times
        self.cursor.execute("""
            SELECT t.trip_id, t.call_type, MIN(p.timestamp) AS start_time, MAX(p.timestamp) AS end_time
            FROM trips t
            JOIN positions p ON t.trip_id = p.trip_id
            GROUP BY t.trip_id, t.call_type
            HAVING COUNT(p.position_id) > 1
        """)
        trips = self.cursor.fetchall()  # (trip_id, call_type, start_time, end_time)

        stats = defaultdict(lambda: {'total_duration':0.0, 'total_distance':0.0, 'count':0})
        band_counts = defaultdict(lambda: defaultdict(int))
        bands = ['00–06','06–12','12–18','18–24']

        for trip_id, call_type, start_time, end_time in trips:
            # Trip duration in minutes
            duration_min = (end_time - start_time).total_seconds() / 60
            stats[call_type]['total_duration'] += duration_min
            stats[call_type]['count'] += 1

            # Time band
            band = bands[start_time.hour // 6]
            band_counts[call_type][band] += 1

            # Fetch positions for this trip only
            self.cursor.execute("""
                SELECT latitude, longitude
                FROM positions
                WHERE trip_id = %s
                ORDER BY timestamp
            """, (trip_id,))
            rows = self.cursor.fetchall()
            if len(rows) < 2:
                continue

            # Vectorized Haversine distance
            coords = np.array(rows)  # shape (n_points, 2)
            lat1, lon1 = np.radians(coords[:-1,0]), np.radians(coords[:-1,1])
            lat2, lon2 = np.radians(coords[1:,0]), np.radians(coords[1:,1])
            dlat, dlon = lat2-lat1, lon2-lon1
            a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            distance_km = 6371 * c
            stats[call_type]['total_distance'] += np.sum(distance_km)

        # Build final table
        rows_final = []
        for call_type in stats:
            count = stats[call_type]['count']
            avg_duration = stats[call_type]['total_duration'] / count if count>0 else 0
            avg_distance = stats[call_type]['total_distance'] / count if count>0 else 0
            rows_final.append([
                call_type,
                round(avg_duration, 2),
                round(avg_distance, 2),
                round(band_counts[call_type]['00–06']/count*100, 2),
                round(band_counts[call_type]['06–12']/count*100, 2),
                round(band_counts[call_type]['12–18']/count*100, 2),
                round(band_counts[call_type]['18–24']/count*100, 2)
            ])

        headers = ['call_type','avg_duration_min','avg_distance_km','pct_00-06','pct_06-12','pct_12-18','pct_18-24']
        print(tabulate(rows_final, headers=headers, tablefmt='psql'))
        return rows_final

    
    def task5(self):
        print("Task 5: Find the taxis with the most total hours driven and total distance driven.")

        # Precompute trip start and end times
        self.cursor.execute("""
            SELECT t.taxi_id, t.trip_id, MIN(p.timestamp) AS start_time, MAX(p.timestamp) AS end_time
            FROM trips t
            JOIN positions p ON t.trip_id = p.trip_id
            GROUP BY t.taxi_id, t.trip_id
        """)
        trips = self.cursor.fetchall()  # list of (taxi_id, trip_id, start_time, end_time)

        taxi_stats = {}  # taxi_id: {'total_hours': ..., 'total_distance': ...}

        for taxi_id, trip_id, start_time, end_time in trips:
            # Trip duration in hours
            duration_hours = (end_time - start_time).total_seconds() / 3600

            # Fetch positions for this trip only
            self.cursor.execute("""
                SELECT latitude, longitude
                FROM positions
                WHERE trip_id = %s
                ORDER BY timestamp
            """, (trip_id,))
            rows = self.cursor.fetchall()
            if len(rows) < 2:
                continue

            # Vectorized Haversine distance
            coords = np.array(rows)
            lat1, lon1 = np.radians(coords[:-1,0]), np.radians(coords[:-1,1])
            lat2, lon2 = np.radians(coords[1:,0]), np.radians(coords[1:,1])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            distance_km = 6371 * c
            total_distance = np.sum(distance_km)

            # Update taxi stats
            if taxi_id not in taxi_stats:
                taxi_stats[taxi_id] = {'total_hours': 0.0, 'total_distance': 0.0}
            taxi_stats[taxi_id]['total_hours'] += duration_hours
            taxi_stats[taxi_id]['total_distance'] += total_distance

        rows_final = [
            [taxi_id, round(data['total_hours'], 2), round(data['total_distance'], 2)]
            for taxi_id, data in taxi_stats.items()
        ]
        # Sort by total_hours descending
        rows_final.sort(key=lambda x: x[1], reverse=True)

        headers = ['taxi_id', 'total_hours', 'total_distance_km']
        print(tabulate(rows_final[:20], headers=headers, tablefmt='psql'))
        return rows_final
    
    def task6(self):
        print("Task 6: Find trips that passed within 100 m of Porto City Hall.")
        cityhall_coord = (41.15794, -8.62911)

        # Get distinct trip IDs
        self.cursor.execute("SELECT DISTINCT trip_id FROM positions")
        trips = [row[0] for row in self.cursor.fetchall()]

        trips_near = set()

        for trip_id in trips:
            # Fetch positions for this trip only
            self.cursor.execute("""
                SELECT latitude, longitude
                FROM positions
                WHERE trip_id = %s
            """, (trip_id,))
            rows = self.cursor.fetchall()
            if len(rows) == 0:
                continue

            coords = np.array(rows)
            # Vectorized distance computation
            lat1 = np.radians(coords[:,0])
            lon1 = np.radians(coords[:,1])
            lat2 = np.radians(cityhall_coord[0])
            lon2 = np.radians(cityhall_coord[1])

            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            distance_m = 6371000 * c  # in meters

            if np.any(distance_m <= 100):
                trips_near.add(trip_id)

        trips_near = list(trips_near)
        print(f"Found {len(trips_near)} trips within 100 m of City Hall.")
        print(tabulate([[tid] for tid in trips_near[:20]], headers=['trip_id'], tablefmt='psql'))
        return trips_near
    
    def task7(self):
        print("Task 7: Identify the number of invalid trips (less than 3 GPS points).")
        query = """
            SELECT COUNT(*) AS invalid_trips
            FROM (
                SELECT trip_id
                FROM positions
                GROUP BY trip_id
                HAVING COUNT(*) < 3
            ) AS invalid;
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows
    
    def task8(self):
        print("Task 8: Find pairs of different taxis that were within 5m and within 5s of each other at least once.")

        query = """
        SELECT 
            t1.taxi_id AS taxi_a,
            t2.taxi_id AS taxi_b
        FROM positions p1
        JOIN trips t1 ON p1.trip_id = t1.trip_id
        JOIN positions p2 ON p2.trip_id <> p1.trip_id
            AND p2.timestamp BETWEEN p1.timestamp - INTERVAL 5 SECOND 
                                AND p1.timestamp + INTERVAL 5 SECOND
            AND p2.latitude BETWEEN p1.latitude - 0.000045 AND p1.latitude + 0.000045
            AND p2.longitude BETWEEN p1.longitude - 0.000045 AND p1.longitude + 0.000045
        JOIN trips t2 ON p2.trip_id = t2.trip_id
        WHERE t1.taxi_id < t2.taxi_id
        AND (
            6371000 * 2 * ASIN(
                SQRT(
                    POWER(SIN(RADIANS(p1.latitude - p2.latitude) / 2), 2) +
                    COS(RADIANS(p1.latitude)) * COS(RADIANS(p2.latitude)) *
                    POWER(SIN(RADIANS(p1.longitude - p2.longitude) / 2), 2)
                )
            )
        ) <= 5;

        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        print(tabulate(rows, headers=self.cursor.column_names))
        return rows
    
    from tabulate import tabulate

    def task9(self):
        print("Task 9: Find trips that started on one day and ended on the next (midnight crossers).")

        query = """
            SELECT 
                t.trip_id,
                t.taxi_id,
                DATE(MIN(p.timestamp)) AS start_date,
                DATE(MAX(p.timestamp)) AS end_date,
                TIMESTAMPDIFF(MINUTE, MIN(p.timestamp), MAX(p.timestamp)) AS duration_minutes
            FROM trips t
            JOIN positions p ON t.trip_id = p.trip_id
            GROUP BY t.trip_id, t.taxi_id
            HAVING DATE(MIN(p.timestamp)) <> DATE(MAX(p.timestamp))
            ORDER BY start_date
            LIMIT 50;
        """

        self.cursor.execute(query)
        rows = self.cursor.fetchall()

        count_query = """
            SELECT COUNT(*) AS total_midnight_crossers
            FROM (
                SELECT t.trip_id
                FROM trips t
                JOIN positions p ON t.trip_id = p.trip_id
                GROUP BY t.trip_id, t.taxi_id
                HAVING DATE(MIN(p.timestamp)) <> DATE(MAX(p.timestamp))
            ) AS midnight_trips;
        """

        self.cursor.execute(count_query)
        total = self.cursor.fetchone()[0]
        print(f"Total midnight-crossing trips: {total}\n")
        print(f"\n(first 50 shown)\n")
        print(tabulate(rows, headers=self.cursor.column_names, tablefmt='psql'))
        

        return rows

    
    def task10(self):
        print("Task 10: Find trips whose start and end points are within 50 m of each other (circular trips).")

        # Fetch start and end coordinates for each trip
        query = """
            SELECT 
                t.trip_id,
                t.taxi_id,
                MIN(p.timestamp) AS start_time,
                MAX(p.timestamp) AS end_time,
                SUBSTRING_INDEX(
                    SUBSTRING_INDEX(GROUP_CONCAT(p.latitude ORDER BY p.timestamp), ',', 1),
                    ',', -1
                ) AS start_lat,
                SUBSTRING_INDEX(
                    SUBSTRING_INDEX(GROUP_CONCAT(p.longitude ORDER BY p.timestamp), ',', 1),
                    ',', -1
                ) AS start_lon,
                SUBSTRING_INDEX(
                    SUBSTRING_INDEX(GROUP_CONCAT(p.latitude ORDER BY p.timestamp DESC), ',', 1),
                    ',', -1
                ) AS end_lat,
                SUBSTRING_INDEX(
                    SUBSTRING_INDEX(GROUP_CONCAT(p.longitude ORDER BY p.timestamp DESC), ',', -1),
                    ',', -1
                ) AS end_lon
            FROM trips t
            JOIN positions p ON t.trip_id = p.trip_id
            GROUP BY t.trip_id, t.taxi_id;
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()

        circular_trips = []
        for trip_id,taxi_id, start_time, end_time, start_lat, start_lon, end_lat, end_lon in rows:
            try:
                start = (float(start_lat), float(start_lon))
                end = (float(end_lat), float(end_lon))
                distance_m = haversine(start, end, unit=Unit.METERS)
                if distance_m <= 50:
                    circular_trips.append((trip_id, taxi_id, round(distance_m, 2)))
            except (TypeError, ValueError):
                continue

        print(f"Found {len(circular_trips)} circular trips (start and end within 50 m).")
        print(tabulate(circular_trips[:20], headers=['trip_id', 'taxi_id', 'distance_m'], tablefmt='psql'))
        return circular_trips

    def task11(self):
        print("Task 11: Compute average idle time between consecutive trips per taxi.")

        # Fetch start and end times for all trips
        query = """
            SELECT 
                t.taxi_id,
                t.trip_id,
                MIN(p.timestamp) AS start_time,
                MAX(p.timestamp) AS end_time
            FROM trips t
            JOIN positions p ON t.trip_id = p.trip_id
            GROUP BY t.taxi_id, t.trip_id
            ORDER BY t.taxi_id, start_time;
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()

        taxi_trips = defaultdict(list)
        for taxi_id, trip_id, start_time, end_time in rows:
            taxi_trips[taxi_id].append((start_time, end_time))

        # Compute idle times between consecutive trips
        taxi_idle_stats = []
        for taxi_id, trips in taxi_trips.items():
            if len(trips) < 2:
                continue
            trips.sort(key=lambda x: x[0])
            idle_times = []
            for i in range(len(trips) - 1):
                idle = (trips[i+1][0] - trips[i][1]).total_seconds() / 3600
                if idle > 0:
                    idle_times.append(idle)
            if idle_times:
                avg_idle = sum(idle_times) / len(idle_times)
                taxi_idle_stats.append((taxi_id, round(avg_idle, 2)))

        # Sort and print
        taxi_idle_stats.sort(key=lambda x: x[1], reverse=True)
        print(tabulate(taxi_idle_stats[:20], headers=['taxi_id', 'avg_idle_hours'], tablefmt='psql'))

        return taxi_idle_stats

def main():
    program = None
    try:
        tasks = PortoTasks()
        # _ = tasks.task1()
        # _ = tasks.task2()
        # _ = tasks.task3()
        # _ = tasks.task4a()
        # _  = tasks.task4b()
        # _ = tasks.task5()
        # _ = tasks.task6()
        # _ = tasks.task7()
        # _ = tasks.task8()
        # _ = tasks.task9()
        # _ = tasks.task10()
        # _ = tasks.task11()
        
    except Exception as e:
        print("ERROR: Failed to use database:", e)
    finally:
        if program:
            program.connection.close_connection()

if __name__ == '__main__':
    main()