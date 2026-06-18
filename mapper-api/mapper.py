from db import get_conn
from osrm_client import get_route

MAX_DISTANCE = 50000

def run_mapping(max_distance=MAX_DISTANCE):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, latitude, longitude
        FROM tourism_place_tbl
        WHERE status = 'ACTIVE'
    """)
    places = cur.fetchall()

    cur.execute("""
        SELECT id, latitude, longitude
        FROM tourism_service_tbl
        WHERE status = 'ACTIVE'
    """)
    services = cur.fetchall()

    inserted = 0

    for p in places:
        place_id, plat, plon = p

        for s in services:
            service_id, slat, slon = s

            route = get_route(plat, plon, slat, slon)

            if not route:
                continue

            distance = route["distance"]
            duration = route["duration"]

            distance_km = round(distance / 1000, 3)
            travel_mode = "driving"  # OSRM default

            if distance <= max_distance:

                cur.execute("""
                    MERGE INTO tourism_mapping_tbl t
                    USING (
                        SELECT :place_id AS place_id, :service_id AS service_id FROM dual
                    ) src
                    ON (t.place_id = src.place_id AND t.service_id = src.service_id)
                    WHEN NOT MATCHED THEN
                        INSERT (
                            place_id,
                            service_id,
                            distance_meter,
                            distance_km,
                            duration_second,
                            travel_mode
                        )
                        VALUES (
                            :place_id,
                            :service_id,
                            :distance_meter,
                            :distance_km,
                            :duration_second,
                            :travel_mode
                        )
                """, {
                    "place_id": place_id,
                    "service_id": service_id,
                    "distance_meter": distance,
                    "distance_km": distance_km,
                    "duration_second": duration,
                    "travel_mode": travel_mode
                })

                inserted += 1

    conn.commit()
    cur.close()
    conn.close()

    return inserted
