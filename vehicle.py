# vehicle.py
from typing import List, Dict, Optional

class Package:
    def __init__(self, package_id: int, destination: str):
        self.id = package_id
        self.destination = destination

class Truck:
    MAX_CAPACITY = 40  # Máximo 40 paquetes por camión

    def __init__(self, truck_id: int, origin: str):
        self.truck_id = truck_id
        self.origin = origin
        self.packages: List[Package] = []
        self.current_city = origin
        self.total_distance = 0.0
        self.route: List[str] = []
        self.time_hours = 0.0

    def add_package(self, package: Package) -> bool:
        """Intenta agregar un paquete. Devuelve False si ya está lleno."""
        if len(self.packages) >= Truck.MAX_CAPACITY:
            return False
        self.packages.append(package)
        return True

    def is_full(self) -> bool:
        return len(self.packages) >= Truck.MAX_CAPACITY

    def assign_route(self, route: List[str], time_hours: float):
        """Asigna la mejor ruta encontrada al camión."""
        self.route = route
        self.time_hours = time_hours
        self.total_distance = time_hours * 80  # suponemos promedio 80km/h

    def unload_packages(self):
        """Simula la descarga de paquetes en las paradas."""
        for pkg in self.packages:
            print(f"Camión {self.truck_id}: Entregando paquete {pkg.id} en {pkg.destination}")
        self.packages.clear()

    def __repr__(self):
        return (
            f"🚚 Furgoneta {self.truck_id} | Paquetes: {len(self.packages)} | "
            f"Ruta: {self.route if self.route else 'No asignada'} | "
            f"Duración estimada: {round(self.time_hours, 2)}h"
        )
