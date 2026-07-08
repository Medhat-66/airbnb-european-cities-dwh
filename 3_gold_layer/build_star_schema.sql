-- Gold Layer - Star Schema Build Script
-- Engine: DuckDB
-- Source: data/silver/silver_listings.parquet

-- =====================================================
-- 1. Load Silver data as a view
-- =====================================================
CREATE OR REPLACE VIEW silver_listings AS
SELECT * FROM read_parquet('data/silver/silver_listings.parquet');

-- =====================================================
-- 2. Dimension: dim_city
-- =====================================================
CREATE OR REPLACE TABLE dim_city AS
SELECT
    ROW_NUMBER() OVER (ORDER BY source_city) AS city_id,
    source_city AS city_name,
    ROUND(AVG(lat), 6) AS avg_lat,
    ROUND(AVG(lng), 6) AS avg_lng,
    COUNT(*) AS total_listings
FROM silver_listings
GROUP BY source_city;

-- =====================================================
-- 3. Dimension: dim_room_type
-- =====================================================
CREATE OR REPLACE TABLE dim_room_type AS
SELECT
    ROW_NUMBER() OVER (ORDER BY room_type, room_shared, room_private) AS room_type_id,
    room_type,
    room_shared,
    room_private
FROM (
    SELECT DISTINCT room_type, room_shared, room_private
    FROM silver_listings
);

-- =====================================================
-- 4. Dimension: dim_day_type
-- =====================================================
CREATE OR REPLACE TABLE dim_day_type AS
SELECT
    ROW_NUMBER() OVER (ORDER BY source_day_type) AS day_type_id,
    source_day_type AS day_type
FROM (
    SELECT DISTINCT source_day_type
    FROM silver_listings
);

-- =====================================================
-- 5. Fact: fact_listings
-- =====================================================
CREATE OR REPLACE TABLE fact_listings AS
SELECT
    ROW_NUMBER() OVER () AS listing_id,
    c.city_id,
    r.room_type_id,
    d.day_type_id,
    s.realSum AS price,
    s.price_per_person,
    s.person_capacity,
    s.bedrooms,
    s.host_is_superhost,
    s.multi,
    s.biz,
    s.cleanliness_rating,
    s.guest_satisfaction_overall,
    s.dist,
    s.metro_dist,
    s.attr_index,
    s.attr_index_norm,
    s.rest_index,
    s.rest_index_norm
FROM silver_listings s
JOIN dim_city c
    ON s.source_city = c.city_name
JOIN dim_room_type r
    ON s.room_type = r.room_type
    AND s.room_shared = r.room_shared
    AND s.room_private = r.room_private
JOIN dim_day_type d
    ON s.source_day_type = d.day_type;

-- =====================================================
-- 6. Quick sanity checks
-- =====================================================
SELECT 'dim_city' AS table_name, COUNT(*) AS row_count FROM dim_city
UNION ALL
SELECT 'dim_room_type', COUNT(*) FROM dim_room_type
UNION ALL
SELECT 'dim_day_type', COUNT(*) FROM dim_day_type
UNION ALL
SELECT 'fact_listings', COUNT(*) FROM fact_listings;