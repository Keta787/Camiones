# maps_api.py
import os
import requests
from typing import Tuple, Dict

BASE_URL_GEOCODE = "https://api.openrouteservice.org/geocode/search"
BASE_URL_ROUTE = "https://api.openrouteservice.org/v2/directions/driving-car"

class ORSClient:
    def __init__(self):
        self.api_key = os.getenv("ORS_API_KEY")
        if not self.api_key:
            print("⚠️  ORS_API_KEY no definida. El modo offline requerirá tiempos manuales.")
        self._geocode_cache: Dict[str, Tuple[float, float]] = {}
        self._route_cache: Dict[Tuple[str, str], float] = {}

    def geocode(self, place_name: str) -> Tuple[float, float]:
        """Convierte el nombre de una ciudad o lugar en coordenadas (lon, lat)."""
        key = place_name.strip().capitalize()
        if key in self._geocode_cache:
            return self._geocode_cache[key]

        if not self.api_key:
            raise RuntimeError("ORS_API_KEY no definida. No se puede geocodificar.")

        params = {"api_key": self.api_key, "text": place_name, "size": 1}
        resp = requests.get(BASE_URL_GEOCODE, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        if "features" not in data or not data["features"]:
            raise ValueError(f"No se pudo geocodificar '{place_name}'. Respuesta ORS: {data}")

        coords = data["features"][0]["geometry"]["coordinates"]
        lon, lat = float(coords[0]), float(coords[1])
        self._geocode_cache[key] = (lon, lat)
        return lon, lat

    def travel_time_hours(self, a: str, b: str) -> float:
        """Calcula el tiempo estimado de viaje (en horas) entre dos lugares."""
        key = (a.strip().capitalize(), b.strip().capitalize())
        if key in self._route_cache:
            return self._route_cache[key]

        if not self.api_key:
            raise RuntimeError("ORS_API_KEY no definida. No se puede consultar rutas.")

        lon_a, lat_a = self.geocode(a)
        lon_b, lat_b = self.geocode(b)

        body = {"coordinates": [[lon_a, lat_a], [lon_b, lat_b]], "units": "m"}
        headers = {"Authorization": self.api_key, "Content-Type": "application/json"}
        resp = requests.post(BASE_URL_ROUTE, json=body, headers=headers, timeout=20)
        resp.raise_for_status()
        data = resp.json()

        if "routes" not in data or not data["routes"]:
            raise ValueError(f"Respuesta inesperada ORS route: {data}")

        duration_seconds = data["routes"][0]["summary"].get("duration")
        if duration_seconds is None:
            distance_m = data["routes"][0]["summary"].get("distance", 0.0)
            hours = (distance_m / 1000.0) / 50.0  # estimación a 50 km/h
        else:
            hours = float(duration_seconds) / 3600.0

        # guardar en cache
        self._route_cache[key] = hours
        self._route_cache[(key[1], key[0])] = hours
        return hours
