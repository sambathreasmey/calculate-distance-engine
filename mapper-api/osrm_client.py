import requests

OSRM_URL = "http://localhost:5000"

def get_route(lat1, lon1, lat2, lon2):
    url = f"{OSRM_URL}/route/v1/driving/{lon1},{lat1};{lon2},{lat2}"

    params = {
        "overview": "false",
        "alternatives": "false",
        "steps": "false"
    }

    res = requests.get(url, params=params)
    data = res.json()

    if data.get("code") != "Ok":
        return None

    route = data["routes"][0]

    return {
        "distance": route["distance"],
        "duration": route["duration"]
    }
