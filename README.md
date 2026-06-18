# Mapper API

A routing/mapping API for Cambodia, built on top of [OSRM](http://project-osrm.org/) (Open Source Routing Machine).

## Project Structure

```
mapper-api/
├── db.py              # Database connection / queries
├── main.py            # Application entry point
├── mapper.py          # Core mapping / route logic
├── osrm_client.py     # Client wrapper for calling the OSRM routing service
├── requirements.txt   # Python dependencies
├── osrm/
│   ├── Dockerfile        # Builds the OSRM backend with Cambodia map data
│   └── download_pbf.py   # Downloads the latest Cambodia OSM extract from Geofabrik
└── .gitignore
```

## Prerequisites

- Python 3.x
- Docker
- pip

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd mapper-api
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Download the Cambodia map data

```bash
cd osrm
python download_pbf.py
```

This downloads `cambodia-latest.osm.pbf` from Geofabrik. The script skips the download automatically if the file already exists — delete it first to force a refresh.

### 4. Build and run the OSRM backend

```bash
docker build -t mapper-osrm .
docker run -p 5000:5000 mapper-osrm
```

The OSRM server will be available at `http://localhost:5000`.

### 5. Run the API

```bash
cd ..
python main.py
```

## Configuration

> TODO: document environment variables / config (e.g. database connection string, OSRM service URL) used by `db.py` and `osrm_client.py`.

## Usage

> TODO: add example requests/responses for the endpoints exposed by `main.py`.

## Updating the map data

To refresh Cambodia's map data:

```bash
cd osrm
rm cambodia-latest.osm.pbf
python download_pbf.py
docker build -t mapper-osrm .
```

## License

> TODO: add license info.
