# optimizer.py
from typing import List
from vehicle import Package, Truck
from graph import Graph
from sort_utils import selection_sort_recursive
from search_utils import binary_search_recursive

class RouteOptimizer:
    """
    Optimiza rutas por vehículo usando heurística:
      - valida ubicaciones
      - distribuye paquetes (si no se hizo antes)
      - para cada vehículo crea secuencia de paradas ordenadas por cercanía desde el origen
      - encadena rutas usando Dijkstra del grafo
    """
    def __init__(self, grafo: Graph, origin: str, vehicles: List[Truck], packages: List[Package]):
        self.grafo = grafo
        self.origin = origin.strip().capitalize()
        self.vehicles = vehicles
        self.packages = packages

    def validate_locations(self) -> bool:
        nodes = self.grafo.nodes_sorted()
        ok = True
        if not binary_search_recursive(nodes, self.origin):
            print(f"  ❌ Origen no existe en el grafo: {self.origin}")
            ok = False
        for p in self.packages:
            if not binary_search_recursive(nodes, p.destination):
                print(f"  ❌ Destino no existe en el grafo: {p.destination}")
                ok = False
        return ok

    def distribute_if_needed(self):
        # Si ya hay paquetes cargados en trucks, asumimos que distribución fue previa.
        total_loaded = sum(len(t.packages) for t in self.vehicles)
        if total_loaded == 0 and self.packages:
            # simple round-robin
            from package_distributor import distribute_round_robin
            unassigned = distribute_round_robin(self.packages, self.vehicles)
            if unassigned:
                print(f"⚠️ Paquetes no asignados por falta de capacidad: {len(unassigned)}")
            return unassigned
        return []

    def plan_routes(self):
        for v in self.vehicles:
            destinos = list({pkg.destination for pkg in v.packages})
            if not destinos:
                v.asign_route([], 0.0)
                continue
            # ordenar destinos por distancia desde origin
            pairs = []
            for d in destinos:
                dist_from_origin, _ = self.grafo.dijkstra(self.origin, d)
                pairs.append((dist_from_origin, d))
            pairs_sorted = selection_sort_recursive(pairs.copy(), 0)
            ordered_destinos = [t[1] for t in pairs_sorted]

            # encadenar rutas: origin -> d1 -> d2 ...
            ruta = [self.origin]
            tiempo_total = 0.0
            current = self.origin
            for dest in ordered_destinos:
                d, path = self.grafo.dijkstra(current, dest)
                if d == float('inf'):
                    tiempo_total = float('inf')
                    ruta.append(f"(no-path->{dest})")
                    current = dest
                    continue
                tiempo_total += d
                ruta.extend(path[1:])
                current = dest

            # regreso al origen
            back_d, _ = self.grafo.dijkstra(current, self.origin)
            if back_d != float('inf'):
                tiempo_total += back_d

            v.asign_route(ruta, tiempo_total)

    def optimize(self):
        if not self.validate_locations():
            print("Corrige el grafo o los destinos.")
            return None
        unassigned = self.distribute_if_needed()
        self.plan_routes()
        return {"vehicles": self.vehicles, "unassigned": unassigned}
