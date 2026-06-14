-- Create tables
CREATE TABLE IF NOT EXISTS tourism_place_tbl (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    lat DOUBLE PRECISION,
    long DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hotel_tbl (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    lat DOUBLE PRECISION,
    long DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mapping_tbl (
    id SERIAL PRIMARY KEY,
    tourism_id INTEGER NOT NULL REFERENCES tourism_place_tbl(id) ON DELETE CASCADE,
    hotel_id INTEGER NOT NULL REFERENCES hotel_tbl(id) ON DELETE CASCADE,
    distance_km NUMERIC(10,6) NOT NULL,
    estimate_duration TEXT,
    travel_times JSONB,
    method VARCHAR(20) DEFAULT 'vincenty',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(tourism_id, hotel_id)
);

CREATE INDEX IF NOT EXISTS idx_mapping_tourism ON mapping_tbl(tourism_id);
CREATE INDEX IF NOT EXISTS idx_mapping_hotel ON mapping_tbl(hotel_id);
CREATE INDEX IF NOT EXISTS idx_mapping_distance ON mapping_tbl(distance_km);

-- Function to refresh mapping for a tourism place
CREATE OR REPLACE FUNCTION refresh_tourism_mapping(t_id INTEGER)
RETURNS VOID AS $$
DECLARE
    p_lat DOUBLE PRECISION;
    p_lon DOUBLE PRECISION;
    h RECORD;
    result JSON;
BEGIN
    -- Get place location
    SELECT lat, long INTO p_lat, p_lon FROM tourism_place_tbl WHERE id = t_id;
    IF p_lat IS NULL OR p_lon IS NULL THEN
        RETURN;
    END IF;

    -- Delete old mappings
    DELETE FROM mapping_tbl WHERE tourism_id = t_id;

    -- Recalculate for all hotels within 50km
    FOR h IN SELECT id, lat, long FROM hotel_tbl WHERE lat IS NOT NULL AND long IS NOT NULL LOOP
        -- Call distance calculation via internal HTTP (or direct import in Python)
        -- For simplicity, we'll handle in Python layer
        NULL;
    END LOOP;
END;
$$ LANGUAGE plpgsql;
