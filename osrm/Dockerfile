# FROM osrm/osrm-backend:latest

# WORKDIR /data

# COPY osrm-data/ /data/

# EXPOSE 5000

# CMD ["osrm-routed", "--algorithm", "mld", "/data/cambodia-latest.osrm"]

FROM osrm/osrm-backend:latest

WORKDIR /data

# Only the raw OSM extract is needed as input now
COPY cambodia-latest.osm.pbf /data/cambodia-latest.osm.pbf

# Run the full OSRM preprocessing pipeline (MLD algorithm) at build time
RUN osrm-extract -p /opt/car.lua /data/cambodia-latest.osm.pbf \
 && osrm-partition /data/cambodia-latest.osrm \
 && osrm-customize /data/cambodia-latest.osrm

EXPOSE 5000

CMD ["osrm-routed", "--algorithm", "mld", "/data/cambodia-latest.osrm"]