from typing import Any

def point_geojson(lat: float, lon: float) -> dict:
    return {"type": "Point", "coordinates": [float(lon), float(lat)]}


def bbox_filter_query(query, model, min_lon: float, min_lat: float, max_lon: float, max_lat: float):
    if hasattr(model, "latitude") and hasattr(model, "longitude"):
        return query.filter(model.latitude >= min_lat, model.latitude <= max_lat,
                            model.longitude >= min_lon, model.longitude <= max_lon)
    return query
