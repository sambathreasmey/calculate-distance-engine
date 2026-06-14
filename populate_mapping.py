import psycopg2
import os
import httpx
import sys

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://tourism_user:tourism_pass@postgres:5432/tourism_db")
DISTANCE_URL = "http://localhost:8000/distance"

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def populate_mapping(specific_id=None, is_hotel=False):
    conn = get_db_connection()
    cur = conn.cursor()

    # Get places and hotels
    cur.execute("SELECT id, lat, long FROM tourism_place_tbl")
    places = cur.fetchall()

    cur.execute("SELECT id, lat, long FROM hotel_tbl")
    hotels = cur.fetchall()

    processed = 0

    for p_id, p_lat, p_lon in places:
        for h_id, h_lat, h_lon in hotels:
            if specific_id:
                if is_hotel and h_id != specific_id:
                    continue
                if not is_hotel and p_id != specific_id:
                    continue

            # Calculate distance
            try:
                resp = httpx.post(DISTANCE_URL, json={
                    "from_lat": p_lat, "from_lon": p_lon,
                    "to_lat": h_lat, "to_lon": h_lon
                }, timeout=5.0)
                if resp.status_code == 200:
                    data = resp.json()
                    km = data["km"]

                    if km > 50:
                        continue

                    # Get best duration
                    best = next((t for t in data["travel_times"] if t["mode"] in ["driving_hwy", "driving_city"]), data["travel_times"][0])

                    cur.execute("""
                        INSERT INTO mapping_tbl 
                        (tourism_id, hotel_id, distance_km, estimate_duration, travel_times, updated_at)
                        VALUES (%s, %s, %s, %s, %s, NOW())
                        ON CONFLICT (tourism_id, hotel_id) 
                        DO UPDATE SET 
                            distance_km = EXCLUDED.distance_km,
                            estimate_duration = EXCLUDED.estimate_duration,
                            travel_times = EXCLUDED.travel_times,
                            updated_at = NOW()
                    """, (p_id, h_id, km, best["human"], json.dumps(data["travel_times"])))
                    processed += 1
            except Exception as e:
                print(f"Error calculating {p_id}-{h_id}: {e}")

    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ Processed {processed} mappings.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        id_val = int(sys.argv[1])
        populate_mapping(id_val, is_hotel=len(sys.argv) > 2)
    else:
        populate_mapping()
