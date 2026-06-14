# Tourism & Hotel Distance Service

A complete microservice for calculating distances between tourism places and hotels using accurate geographic calculations (Vincenty, Haversine, etc.).

## Features

- **FastAPI Distance Microservice** with Haversine + Vincenty algorithms
- **PostgreSQL** database with three tables:
  - `tourism_place_tbl`
  - `hotel_tbl`
  - `mapping_tbl` (pre-computed distances < 50km)
- Automatic mapping population
- CRUD endpoints for tourism places and hotels
- DELETE endpoints with cascade cleanup
- Refresh mapping endpoints
- Docker Compose setup

## Project Structure

```
tourism-distance-project/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── init.sql
├── insert_sample_data.py
├── populate_mapping.py
├── README.md
└── app/
    ├── __init__.py
    ├── distance.py
    └── main.py
```

## Quick Start

1. **Start the services**

```bash
docker-compose up -d --build
```

2. **Insert sample data**

```bash
docker-compose exec distance-service python insert_sample_data.py
```

3. **Populate distance mappings (< 50km)**

```bash
docker-compose exec distance-service python populate_mapping.py
```

## API Endpoints

### Distance Calculation
- `POST /distance` - Calculate distance between two coordinates

### Tourism Places
- `POST /tourism-places` - Create new tourism place
- `GET /tourism-places` - List all
- `DELETE /tourism-places/{id}` - Delete (auto cleans mappings)

### Hotels
- `POST /hotels` - Create new hotel
- `GET /hotels` - List all
- `DELETE /hotels/{id}` - Delete (auto cleans mappings)

### Mapping Management
- `POST /refresh-mapping/tourism/{id}` - Refresh mappings for a place
- `POST /refresh-mapping/hotel/{id}` - Refresh mappings for a hotel

### Health
- `GET /health`
- `GET /ready`

## Database

Connect to Postgres:

```bash
docker-compose exec postgres psql -U tourism_user -d tourism_db
```

Useful queries:

```sql
-- Nearby hotels for a place
SELECT h.name, m.distance_km, m.estimate_duration 
FROM mapping_tbl m
JOIN hotel_tbl h ON h.id = m.hotel_id
WHERE m.tourism_id = 1
ORDER BY m.distance_km;
```

## Tech Stack

- Python + FastAPI
- PostgreSQL
- Docker Compose
- psycopg2

## Development

To rebuild:

```bash
docker-compose down -v
docker-compose up -d --build
```

---

**Made with ❤️ for your tourism project**# calculate-distance-engine
