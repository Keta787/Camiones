
import sys
from maps_api import ORSClient
from graph import Graph
from vehicle import Truck
from package_distributor import create_packages_from_destinations, distribute_round_robin
from optimizer import RouteOptimizer
from utils.validate_place import validate_place

#Primero inicializar: $env:ORS_API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjY4YmRmZmNiMGQxNjQ0ZGI4MWQwYjMxMDFhNmVkMTIzIiwiaCI6Im11cm11cjY0In0="

def build_graph_interactive(ors):
    g = Graph()
    print("\n--- Construcción del grafo (ingresa ciudades y sus adyacentes) ---")
    n = int(input("¿Cuántas ciudades vas a registrar? (ej: 6): ").strip())
    for _ in range(n):
        name = input("Nombre de la ciudad: ").strip().capitalize()
        g.add_node(name)
        m = int(input(f"¿Cuántas adyacentes tiene {name}? (ej: 2): ").strip())
        for i in range(m):
            neighbor = input(f"  Nombre adyacente {i+1}: ").strip().capitalize()
            modo = input(f"  ¿Ingresar tiempo manual entre {name} y {neighbor}? (s/n): ").strip().lower()
            if modo == 's':
                hours = float(input(f"    Tiempo (horas) entre {name} y {neighbor} (ej:1.2): ").strip())
                g.add_edge(name, neighbor, hours, bidirectional=True)
            else:
                # usa ORS si está disponible, si no pide manual
                try:
                    g.add_edge(name, neighbor, hours=None, bidirectional=True)
                except Exception as e:
                    print("    ❌ No se pudo consultar ORS. Ingresa tiempo manual.")
                    hours = float(input(f"    Tiempo (horas) entre {name} y {neighbor} (ej:1.2): ").strip())
                    g.add_edge(name, neighbor, hours, bidirectional=True)
    return g

def main():
    print("=== Simulador CVRPTW (mapas reales / 5 camiones / 200 paquetes) ===")
    ors = ORSClient()

    # validar origen con ayuda de ORS (mejor UX)
    ciudad = input("Ciudad origen (ej: Ibague): ").strip()
    pais = input("País (ej: Colombia): ").strip()
    validated = validate_place(ciudad, pais, ors)
    if not validated:
        print("No se pudo validar origen. Saliendo.")
        sys.exit(1)
    origin_city, origin_country, (lon, lat) = validated
    print(f"Origen confirmado: {origin_city}, {origin_country}")

    # construir grafo
    graph = build_graph_interactive(ors)

    # destinos: por defecto usamos todos menos origen
    nodes = graph.nodes_sorted()
    destinos = [n for n in nodes if n != origin_city]
    if not destinos:
        print("No hay destinos válidos en el grafo. Saliendo.")
        sys.exit(1)

    # crear paquetes aleatorios
    total_pkgs = int(input("Total paquetes a generar (por defecto 200): ").strip() or "200")
    paquetes = create_packages_from_destinations(destinos, total=total_pkgs)
    print(f"Generados {len(paquetes)} paquetes hacia destinos disponibles.")

    # crear 5 camiones
    num_trucks = 5
    cap = int(input("Capacidad por camión (paquetes) [40]: ").strip() or "40")
    trucks = [Truck(i+1, origin_city) for i in range(num_trucks)]
    # ajustar capacidad constante si tu clase usa MAX_CAPACITY fija, aquí usamos Truck.MAX_CAPACITY

    # distribuir paquetes round-robin
    unassigned = distribute_round_robin(paquetes, trucks)
    if unassigned:
        print(f"Paquetes sin asignar: {len(unassigned)} (capacidad ocupada).")

    # optimizar rutas
    optimizer = RouteOptimizer(graph, origin_city, trucks, paquetes)
    result = optimizer.optimize()
    if result is None:
        print("Error en optimización.")
        sys.exit(1)

    vehicles = result["vehicles"]
    unassigned = result["unassigned"]

    # mostrar resultados
    print("\n=== RESULTADO ===")
    total_time = 0.0
    total_assigned = 0
    for v in vehicles:
        print(f"\nCamión {v.id}:")
        print(f"  Paquetes asignados: {len(v.packages)}")
        if v.route:
            print(f"  Ruta (muestra): {' -> '.join(v.route[:12])}{(' -> ...' if len(v.route)>12 else '')}")
            print(f"  Tiempo estimado: {v.route_time:.2f} h {'(OK)' if v.route_time <= v.tiempo_max_horas else '(EXCEDE)'}")
            total_time += (v.route_time if v.route_time != float('inf') else 0.0)
        else:
            print("  Sin ruta asignada.")
        total_assigned += len(v.packages)

    print(f"\nPaquetes totales: {len(paquetes)}, asignados: {total_assigned}, sin asignar: {len(unassigned)}")
    print(f"Tiempo total combinado (suma vehículos): {total_time:.2f} h")
    print("Fin de la simulación.")

if __name__ == '__main__':
    main()
