-- Helper table for Q8 (5 m / 5 s encounters)
CREATE TABLE IF NOT EXISTS trip_points_q8 (
    trip_id         BIGINT,
    taxi_id         VARCHAR(50),
    point_timestamp DATETIME,
    latitude        DOUBLE,
    longitude       DOUBLE,
    bucket_time     BIGINT,
    bucket_lat      INT,
    bucket_lng      INT
) ENGINE = InnoDB;

-- Reset helper
TRUNCATE TABLE trip_points_q8;

-- 1) Jul 2013
INSERT INTO trip_points_q8 (
    trip_id, taxi_id, point_timestamp, latitude, longitude,
    bucket_time, bucket_lat, bucket_lng
)
SELECT
    tp.trip_id,
    t.taxi_id,
    tp.point_timestamp,
    p.latitude,
    p.longitude,
    FLOOR(UNIX_TIMESTAMP(tp.point_timestamp) / 5),
    FLOOR(p.latitude * 1000),
    FLOOR(p.longitude * 1000)
FROM trip_positions AS tp
JOIN positions AS p ON p.position_id = tp.position_id
JOIN trips     AS t ON t.trip_id     = tp.trip_id
WHERE t.timestamp >= '2013-07-01' AND t.timestamp < '2013-08-01';

-- 2) Aug–Sep 2013
INSERT INTO trip_points_q8 (
    trip_id, taxi_id, point_timestamp, latitude, longitude,
    bucket_time, bucket_lat, bucket_lng
)
SELECT
    tp.trip_id,
    t.taxi_id,
    tp.point_timestamp,
    p.latitude,
    p.longitude,
    FLOOR(UNIX_TIMESTAMP(tp.point_timestamp) / 5),
    FLOOR(p.latitude * 1000),
    FLOOR(p.longitude * 1000)
FROM trip_positions AS tp
JOIN positions AS p ON p.position_id = tp.position_id
JOIN trips     AS t ON t.trip_id     = tp.trip_id
WHERE t.timestamp >= '2013-08-01' AND t.timestamp < '2013-10-01';

-- 3) Oct–Dec 2013
INSERT INTO trip_points_q8 (
    trip_id, taxi_id, point_timestamp, latitude, longitude,
    bucket_time, bucket_lat, bucket_lng
)
SELECT
    tp.trip_id,
    t.taxi_id,
    tp.point_timestamp,
    p.latitude,
    p.longitude,
    FLOOR(UNIX_TIMESTAMP(tp.point_timestamp) / 5),
    FLOOR(p.latitude * 1000),
    FLOOR(p.longitude * 1000)
FROM trip_positions AS tp
JOIN positions AS p ON p.position_id = tp.position_id
JOIN trips     AS t ON t.trip_id     = tp.trip_id
WHERE t.timestamp >= '2013-10-01' AND t.timestamp < '2014-01-01';

-- 4) Jan–Mar 2014
INSERT INTO trip_points_q8 (
    trip_id, taxi_id, point_timestamp, latitude, longitude,
    bucket_time, bucket_lat, bucket_lng
)
SELECT
    tp.trip_id,
    t.taxi_id,
    tp.point_timestamp,
    p.latitude,
    p.longitude,
    FLOOR(UNIX_TIMESTAMP(tp.point_timestamp) / 5),
    FLOOR(p.latitude * 1000),
    FLOOR(p.longitude * 1000)
FROM trip_positions AS tp
JOIN positions AS p ON p.position_id = tp.position_id
JOIN trips     AS t ON t.trip_id     = tp.trip_id
WHERE t.timestamp >= '2014-01-01' AND t.timestamp < '2014-04-01';

-- 5) Apr–Jun 2014
INSERT INTO trip_points_q8 (
    trip_id, taxi_id, point_timestamp, latitude, longitude,
    bucket_time, bucket_lat, bucket_lng
)
SELECT
    tp.trip_id,
    t.taxi_id,
    tp.point_timestamp,
    p.latitude,
    p.longitude,
    FLOOR(UNIX_TIMESTAMP(tp.point_timestamp) / 5),
    FLOOR(p.latitude * 1000),
    FLOOR(p.longitude * 1000)
FROM trip_positions AS tp
JOIN positions AS p ON p.position_id = tp.position_id
JOIN trips     AS t ON t.trip_id     = tp.trip_id
WHERE t.timestamp >= '2014-04-01' AND t.timestamp < '2014-07-01';

SELECT COUNT(*) AS cnt FROM trip_points_q8;

ALTER TABLE trip_points_q8
  ADD INDEX idx_bucket (bucket_time, bucket_lat, bucket_lng),
  ADD INDEX idx_taxi_time (taxi_id, point_timestamp);

WITH pair_hits AS (
    SELECT LEAST(tp1.taxi_id, tp2.taxi_id) AS taxi_a,
           GREATEST(tp1.taxi_id, tp2.taxi_id) AS taxi_b
    FROM trip_points_q8 tp1
    JOIN trip_points_q8 tp2
      ON tp1.taxi_id < tp2.taxi_id
     AND tp1.bucket_time = tp2.bucket_time
     AND tp1.bucket_lat  = tp2.bucket_lat
     AND tp1.bucket_lng  = tp2.bucket_lng
     AND ABS(TIMESTAMPDIFF(SECOND, tp1.point_timestamp, tp2.point_timestamp)) <= 5
     AND ABS(tp1.latitude  - tp2.latitude)  <= 0.00008
     AND ABS(tp1.longitude - tp2.longitude) <= 0.00010
     AND 6371000 * 2 * ASIN(
           SQRT(
               POWER(SIN(RADIANS(tp2.latitude - tp1.latitude) / 2), 2) +
               COS(RADIANS(tp1.latitude)) * COS(RADIANS(tp2.latitude)) *
               POWER(SIN(RADIANS(tp2.longitude - tp1.longitude) / 2), 2)
           )
         ) <= 5
    UNION
    SELECT LEAST(tp1.taxi_id, tp2.taxi_id),
           GREATEST(tp1.taxi_id, tp2.taxi_id)
    FROM trip_points_q8 tp1
    JOIN trip_points_q8 tp2
      ON tp1.taxi_id < tp2.taxi_id
     AND tp1.bucket_time = tp2.bucket_time + 1
     AND tp1.bucket_lat  = tp2.bucket_lat
     AND tp1.bucket_lng  = tp2.bucket_lng
     AND ABS(TIMESTAMPDIFF(SECOND, tp1.point_timestamp, tp2.point_timestamp)) <= 5
     AND ABS(tp1.latitude  - tp2.latitude)  <= 0.00008
     AND ABS(tp1.longitude - tp2.longitude) <= 0.00010
     AND 6371000 * 2 * ASIN(
           SQRT(
               POWER(SIN(RADIANS(tp2.latitude - tp1.latitude) / 2), 2) +
               COS(RADIANS(tp1.latitude)) * COS(RADIANS(tp2.latitude)) *
               POWER(SIN(RADIANS(tp2.longitude - tp1.longitude) / 2), 2)
           )
         ) <= 5
    UNION
    SELECT LEAST(tp1.taxi_id, tp2.taxi_id),
           GREATEST(tp1.taxi_id, tp2.taxi_id)
    FROM trip_points_q8 tp1
    JOIN trip_points_q8 tp2
      ON tp1.taxi_id < tp2.taxi_id
     AND tp1.bucket_time = tp2.bucket_time - 1
     AND tp1.bucket_lat  = tp2.bucket_lat
     AND tp1.bucket_lng  = tp2.bucket_lng
     AND ABS(TIMESTAMPDIFF(SECOND, tp1.point_timestamp, tp2.point_timestamp)) <= 5
     AND ABS(tp1.latitude  - tp2.latitude)  <= 0.00008
     AND ABS(tp1.longitude - tp2.longitude) <= 0.00010
     AND 6371000 * 2 * ASIN(
           SQRT(
               POWER(SIN(RADIANS(tp2.latitude - tp1.latitude) / 2), 2) +
               COS(RADIANS(tp1.latitude)) * COS(RADIANS(tp2.latitude)) *
               POWER(SIN(RADIANS(tp2.longitude - tp1.longitude) / 2), 2)
           )
         ) <= 5
)
SELECT COUNT(*) AS pair_count
FROM pair_hits;

SELECT taxi_a, taxi_b
FROM pair_hits
ORDER BY taxi_a, taxi_b
LIMIT 50;