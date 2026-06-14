import logging
import time
import os
import json
import httpx
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.distance import calculate, DistanceResult

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://tourism_user:tourism_pass@postgres:5432/tourism_db")

# Pydantic Models
class LocationBase(BaseModel):
    name: str
    lat: float
    long: float

class TourismPlaceCreate(LocationBase):
    pass

class HotelCreate(LocationBase):
    pass

class DistanceRequest(BaseModel):
    from_lat: float = Field(..., ge=-90, le=90)
    from_lon: float = Field(..., ge=-180, le=180)
    to_lat: float = Field(..., ge=-90, le=90)
    to_lon: float = Field(..., ge=-180, le=180)
    method: str = "vincenty"

class DistanceResponse(BaseModel):
    km: float
    miles: float
    nautical_miles: float
    meters: float
    initial_bearing_deg: float
    compass: str
    midpoint_lat: float
    midpoint_lon: float
    method: str
    travel_times: list
    duration_ms: float

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Distance service starting up")
    yield
    log.info("Distance service shutting down")

app = FastAPI(
    title="Tourism Distance Service",
    description="Distance calculation + Tourism & Hotel management",
    version="1.1.0",
    lifespan=lifespan,
)

# Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    log.info(f"{request.method} {request.url.path} → {response.status_code} ({ms:.1f}ms)")
    return response

# Database helper
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

# Distance endpoint (existing)
@app.post("/distance", response_model=DistanceResponse)
def calculate_distance(req: DistanceRequest):
    t0 = time.perf_counter()
    try:
        result: DistanceResult = calculate(
            req.from_lat, req.from_lon, req.to_lat, req.to_lon, req.method
        )
    except Exception as e:
        raise HTTPException(500, str(e))

    duration_ms = round((time.perf_counter() - t0) * 1000, 3)
    return {
        **result.__dict__,
        "travel_times": [t.__dict__ for t in result.travel_times],
        "duration_ms": duration_ms
    }

# CRUD for Tourism Places
@app.post("/tourism-places/")
def create_tourism_place(place: TourismPlaceCreate):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO tourism_place_tbl (name, lat, long)
                VALUES (%s, %s, %s) RETURNING id
            """, (place.name, place.lat, place.long))
            place_id = cur.fetchone()['id']
            conn.commit()
    return {"id": place_id, "message": "Tourism place created"}

@app.get("/tourism-places/")
def list_tourism_places():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM tourism_place_tbl ORDER BY id")
            return cur.fetchall()

@app.delete("/tourism-places/{place_id}")
def delete_tourism_place(place_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tourism_place_tbl WHERE id = %s RETURNING id", (place_id,))
            deleted = cur.fetchone()
            conn.commit()
            if not deleted:
                raise HTTPException(404, "Tourism place not found")
    return {"message": f"Tourism place {place_id} deleted. Mappings cleaned automatically."}

# CRUD for Hotels
@app.post("/hotels/")
def create_hotel(hotel: HotelCreate):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO hotel_tbl (name, lat, long)
                VALUES (%s, %s, %s) RETURNING id
            """, (hotel.name, hotel.lat, hotel.long))
            hotel_id = cur.fetchone()['id']
            conn.commit()
    return {"id": hotel_id, "message": "Hotel created"}

@app.get("/hotels/")
def list_hotels():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM hotel_tbl ORDER BY id")
            return cur.fetchall()

@app.delete("/hotels/{hotel_id}")
def delete_hotel(hotel_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM hotel_tbl WHERE id = %s RETURNING id", (hotel_id,))
            deleted = cur.fetchone()
            conn.commit()
            if not deleted:
                raise HTTPException(404, "Hotel not found")
    return {"message": f"Hotel {hotel_id} deleted. Mappings cleaned automatically."}

# Refresh mapping endpoints
@app.post("/refresh-mapping/tourism/{tourism_id}")
def refresh_tourism_mapping(tourism_id: int):
    # Call full population for this place
    # For production, better to implement targeted refresh
    return {"message": f"Refresh triggered for tourism place {tourism_id}. Use populate_mapping.py for full update."}

@app.post("/refresh-mapping/hotel/{hotel_id}")
def refresh_hotel_mapping(hotel_id: int):
    return {"message": f"Refresh triggered for hotel {hotel_id}. Use populate_mapping.py for full update."}

# Health checks
@app.get("/health")
def health():
    return {"status": "ok"}
