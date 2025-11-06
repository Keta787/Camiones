# routing_manager.py
import random
from typing import List
from city import City
from graph import CityGraph
from vehicle import Truck, Package
from maps_api import build_distance_matrix
from optimizer import RouteOptimizer

# =====================================================
#        CONFIGURACIÓN GENERAL DEL SISTEMA
# =====================================================

class RoutingManager:
    def __init__(self, origin_city: str):
        self.origin_city = City(origin_city)
        self.trucks: List[Truck] = [Truck(i+1, origin_city) for i in range(5)]
        self.graph = CityGraph()
        self.cities: List[City] = [self.origin_city]

    # -------------------------------------------------
    # AGREGAR CIUDADES Y CONSTRUIR GRAFO
    # -------------------------------------------------
    def add_city(self, name: str):
        city = City(name)
        if city not in self.cities:
            self.cities.append(city)
            self.graph.add_city(city)

    def connect_cities(self, name1: str, name2: str, distance: float):
        """Crea una conexión entre dos ciudades."""
        c1, c2 = City(name1), City(name2)
        self.add_city(name1)
        self.add_city(name2)
        self.graph.connect(c1, c2, distance)

    # -------------------------------------------------
    # DISTRIBUCIÓN DE PAQUETES EN LOS CAMIONES
    # -------------------------------------------------
    def generate_packages(self, total_packages=200):
        """Genera 200 paquetes y los distribuye en los 5 camiones."""
        all_destinations = [c.name for c in self.cities if c.name != self.origin_city.name]
        if len(all_destinations) < 2:
            raise ValueError("Debe haber al menos dos destinos para asignar paquetes.")

        print(f"\nGenerando {total_packages} paquetes aleatorios...\n")

        for i in range(total_packages):
            destination = random.choice(all_destinations)
            pkg = Package(i + 1, destination)

            # Selecciona un camión disponible
            truck = random.choice([t for t in self.trucks if not t.is_full()])
            truck.add_package(pkg)

        for t in self.trucks:
            print(f"Camión {t.truck_id} recibió {len(t.packages)} paquetes.")

    # -------------------------------------------------
    # VALIDACIÓN DE DESTINOS CON API REAL
    # -------------------------------------------------
    def build_real_routes(self):
        """Usa la API para calcular las rutas y distancias reales."""
        print("\nConstruyendo rutas reales usando OpenRouteService...\n")
        dist_matrix, cities = build_distance_matrix(self.cities)
        self.optimizer = RouteOptimizer(cities, dist_matrix)
        return dist_matrix

    # -------------------------------------------------
    # OPTIMIZACIÓN DE RUTA POR CAMIÓN
    # -------------------------------------------------
    def assign_routes_to_trucks(self):
        """Calcula la mejor ruta para cada camión según sus paquetes."""
        for truck in self.trucks:
            if not truck.packages:
                continue

            # Cada camión tiene sus destinos únicos
            destinos = list({pkg.destination for pkg in truck.packages})
            if len(destinos) == 1:
                destinos.append(self.origin_city.name)

            route_cities = [City(self.origin_city.name)] + [City(d) for d in destinos]
            dist_matrix, ordered = build_distance_matrix(route_cities)

            optimizer = RouteOptimizer(route_cities, dist_matrix)
            best_route, best_distance = optimizer.find_best_route()

            truck.assign_route([c.name for c in best_route], best_distance / 80)
            print(f"🧭 Camión {truck.truck_id}: {truck.route} ({round(best_distance,2)} km)")

    # -------------------------------------------------
    # INFORME FINAL
    # -------------------------------------------------
    def summary(self):
        print("\n=================== RESUMEN FINAL ===================")
        for t in self.trucks:
            print(t)
        print("=====================================================")
