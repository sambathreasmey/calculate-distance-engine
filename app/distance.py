"""
Distance calculation engine — Haversine + Vincenty + flat-earth.
Pure math, no external dependencies.
"""

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# Travel time constants
# Each mode: (speed_kmh, label, description)
# ---------------------------------------------------------------------------
_TRAVEL_MODES: List[Tuple[str, float, str]] = [
    ("walking",       5.0,   "Walking ~5 km/h"),
    ("cycling",      20.0,   "Cycling ~20 km/h"),
    ("driving_city", 50.0,   "City driving ~50 km/h"),
    ("driving_hwy",  110.0,  "Highway driving ~110 km/h"),
    ("train",        250.0,  "High-speed train ~250 km/h"),
    ("flying",       900.0,  "Commercial flight ~900 km/h"),
]


@dataclass
class TravelTime:
    mode: str
    speed_kmh: float
    description: str
    hours: float
    minutes: float        # total minutes (for short hops)
    human: str            # e.g. "2 h 15 min" or "45 min"


@dataclass
class DistanceResult:
    km: float
    miles: float
    nautical_miles: float
    meters: float
    initial_bearing_deg: float
    compass: str
    midpoint_lat: float
    midpoint_lon: float
    method: str
    travel_times: List[TravelTime] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Travel time helpers
# ---------------------------------------------------------------------------

def _format_duration(hours: float) -> str:
    """Convert fractional hours to a readable string."""
    total_min = round(hours * 60)
    if total_min < 60:
        return f"{total_min} min"
    h, m = divmod(total_min, 60)
    if m == 0:
        return f"{h} h"
    return f"{h} h {m} min"


def travel_times(km: float) -> List[TravelTime]:
    """Return estimated travel times for all modes given a distance in km."""
    results = []
    for mode, speed_kmh, description in _TRAVEL_MODES:
        hours = km / speed_kmh if speed_kmh > 0 else 0.0
        results.append(TravelTime(
            mode=mode,
            speed_kmh=speed_kmh,
            description=description,
            hours=round(hours, 6),
            minutes=round(hours * 60, 3),
            human=_format_duration(hours),
        ))
    return results


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _to_rad(d: float) -> float:
    return d * math.pi / 180


def _to_deg(r: float) -> float:
    return r * 180 / math.pi


def _compass(deg: float) -> str:
    dirs = ["N","NNE","NE","ENE","E","ESE","SE","SSE",
            "S","SSW","SW","WSW","W","WNW","NW","NNW"]
    return dirs[round(deg / 22.5) % 16]


def _bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    d_lon = _to_rad(lon2 - lon1)
    y = math.sin(d_lon) * math.cos(_to_rad(lat2))
    x = (math.cos(_to_rad(lat1)) * math.sin(_to_rad(lat2))
         - math.sin(_to_rad(lat1)) * math.cos(_to_rad(lat2)) * math.cos(d_lon))
    return (_to_deg(math.atan2(y, x)) + 360) % 360


def _midpoint(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[float, float]:
    d_lon = _to_rad(lon2 - lon1)
    lat1r, lat2r, lon1r = _to_rad(lat1), _to_rad(lat2), _to_rad(lon1)
    Bx = math.cos(lat2r) * math.cos(d_lon)
    By = math.cos(lat2r) * math.sin(d_lon)
    mlat = _to_deg(math.atan2(
        math.sin(lat1r) + math.sin(lat2r),
        math.sqrt((math.cos(lat1r) + Bx) ** 2 + By ** 2)
    ))
    mlon = _to_deg(lon1r + math.atan2(By, math.cos(lat1r) + Bx))
    return round(mlat, 6), round(mlon, 6)


# ---------------------------------------------------------------------------
# Formulas
# ---------------------------------------------------------------------------

def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Spherical model — fast, ~0.3 % error."""
    R = 6371.0
    d_lat = _to_rad(lat2 - lat1)
    d_lon = _to_rad(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(_to_rad(lat1)) * math.cos(_to_rad(lat2))
         * math.sin(d_lon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _vincenty(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """WGS-84 ellipsoid — accurate to ~0.5 mm; falls back to Haversine if non-convergent."""
    a, b, f = 6378137.0, 6356752.314245, 1 / 298.257223563
    L = _to_rad(lon2 - lon1)
    U1 = math.atan((1 - f) * math.tan(_to_rad(lat1)))
    U2 = math.atan((1 - f) * math.tan(_to_rad(lat2)))
    sU1, cU1, sU2, cU2 = math.sin(U1), math.cos(U1), math.sin(U2), math.cos(U2)

    lam = L
    cos2_alpha_sq = sin_sigma = cos_sigma = sigma = cos_2sigma_m = 0.0
    for _ in range(1000):
        sl, cl = math.sin(lam), math.cos(lam)
        sin_sigma = math.sqrt((cU2 * sl) ** 2 + (cU1 * sU2 - sU1 * cU2 * cl) ** 2)
        if sin_sigma == 0:
            return 0.0
        cos_sigma = sU1 * sU2 + cU1 * cU2 * cl
        sigma = math.atan2(sin_sigma, cos_sigma)
        sin_alpha = cU1 * cU2 * sl / sin_sigma
        cos2_alpha_sq = 1 - sin_alpha ** 2
        cos_2sigma_m = (cos_sigma - 2 * sU1 * sU2 / cos2_alpha_sq
                        if cos2_alpha_sq != 0 else 0)
        C = f / 16 * cos2_alpha_sq * (4 + f * (4 - 3 * cos2_alpha_sq))
        lam_prev = lam
        lam = L + (1 - C) * f * sin_alpha * (
            sigma + C * sin_sigma * (cos_2sigma_m + C * cos_sigma * (-1 + 2 * cos_2sigma_m ** 2))
        )
        if abs(lam - lam_prev) < 1e-12:
            break
    else:
        return _haversine(lat1, lon1, lat2, lon2)

    u2 = cos2_alpha_sq * (a ** 2 - b ** 2) / b ** 2
    A_c = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B_c = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    d_sig = B_c * sin_sigma * (
        cos_2sigma_m + B_c / 4 * (
            cos_sigma * (-1 + 2 * cos_2sigma_m ** 2)
            - B_c / 6 * cos_2sigma_m * (-3 + 4 * sin_sigma ** 2) * (-3 + 4 * cos_2sigma_m ** 2)
        )
    )
    return b * A_c * (sigma - d_sig) / 1000


def _flat_earth(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Equirectangular approximation — only accurate for short distances (<100 km)."""
    R = 6371.0
    x = _to_rad(lon2 - lon1) * math.cos(_to_rad((lat1 + lat2) / 2))
    y = _to_rad(lat2 - lat1)
    return R * math.sqrt(x ** 2 + y ** 2)


_METHODS = {
    "vincenty":   _vincenty,
    "haversine":  _haversine,
    "flat_earth": _flat_earth,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def calculate(
    from_lat: float, from_lon: float,
    to_lat: float,   to_lon: float,
    method: str = "vincenty",
) -> DistanceResult:
    """
    Calculate the distance between two geographic points.
    """
    if method not in _METHODS:
        raise ValueError(f"Unknown method '{method}'. Valid: {list(_METHODS)}")

    km = _METHODS[method](from_lat, from_lon, to_lat, to_lon)
    brg = _bearing(from_lat, from_lon, to_lat, to_lon)
    mid = _midpoint(from_lat, from_lon, to_lat, to_lon)

    return DistanceResult(
        km=round(km, 6),
        miles=round(km * 0.621371, 6),
        nautical_miles=round(km * 0.539957, 6),
        meters=round(km * 1000, 3),
        initial_bearing_deg=round(brg, 4),
        compass=_compass(brg),
        midpoint_lat=mid[0],
        midpoint_lon=mid[1],
        method=method,
        travel_times=travel_times(km),
    )
