from __future__ import annotations

from math import atan2, cos, radians, sin, sqrt
from app.models import Coordinate, GeoFence, Shipment

EARTH_RADIUS_KM = 6371.0


def distance_km(a: Coordinate, b: Coordinate) -> float:
    dlat = radians(b.lat - a.lat)
    dlng = radians(b.lng - a.lng)
    lat1 = radians(a.lat)
    lat2 = radians(b.lat)
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    return 2 * EARTH_RADIUS_KM * atan2(sqrt(h), sqrt(1 - h))


def route_intersects_geofence(shipment: Shipment, geofence: GeoFence) -> bool:
    for leg in shipment.original_route.legs:
        for point in leg.coordinates:
            if distance_km(point, geofence.center) <= geofence.radius_km:
                return True
    return False
