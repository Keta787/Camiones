# graph.py
from typing import Dict, List, Tuple, Optional
from maps_api import ORSClient
import heapq

class Node:
    def __init__(self, name: str):
        self.name = name
        self.adjacents: Dict[str, float] = {}  # ciudad -> tiempo en horas

    def add_adjacent(self, neighbor: str, hours: float):
        """Agrega conexión hacia otra ciudad con tiempo de viaje."""
        self.adjacents[neighbor] = hours

class Graph:
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.ors = ORSClient()

    def add_city(self, city_name: str):
        if city_name not in self.nodes:
            self.nodes[city_name] = Node(city_name)

    def add_connection(self, city_a: str, city_b: str):
        """Crea una conexión (bidireccional) usando horas reales de viaje."""
        self.add_city(city_a)
        self.add_city(city_b)
        hours = self.ors.travel_time_hours(city_a, city_b)
        self.nodes[city_a].add_adjacent(city_b, hours)
        self.nodes[city_b].add_adjacent(city_a, hours)

    def get_cities(self) -> List[str]:
        return list(self.nodes.keys())

    def _recursive_dijkstra(self, current: str, visited: set, dist: Dict[str, float], prev: Dict[str, str]):
        """Versión recursiva del algoritmo de Dijkstra."""
        if len(visited) == len(self.nodes):
            return

        # seleccionar el nodo con menor distancia no visitado
        unvisited = [(d, c) for c, d in dist.items() if c not in visited]
        if not unvisited:
            return
        _, u = min(unvisited, key=lambda x: x[0])
        visited.add(u)

        for neighbor, cost in self.nodes[u].adjacents.items():
            alt = dist[u] + cost
            if alt < dist.get(neighbor, float("inf")):
                dist[neighbor] = alt
                prev[neighbor] = u

        self._recursive_dijkstra(current, visited, dist, prev)

    def shortest_path(self, origin: str, destination: str) -> Tuple[List[str], float]:
        """Encuentra la ruta más corta entre dos ciudades."""
        if origin not in self.nodes or destination not in self.nodes:
            raise ValueError(f"Una o ambas ciudades no existen: {origin}, {destination}")

        dist = {city: float("inf") for city in self.nodes}
        prev = {}
        dist[origin] = 0
        visited = set()

        self._recursive_dijkstra(origin, visited, dist, prev)

        # reconstruir camino
        path = []
        current = destination
        while current in prev:
            path.insert(0, current)
            current = prev[current]
        path.insert(0, origin)

        return path, dist[destination]
