# package_distributor.py
import random
from typing import List
from vehicle import Package

def create_packages_from_destinations(destinos: List[str], total=200):
    """Genera 'total' paquetes asignando aleatoriamente destinos de la lista `destinos`."""
    packages = []
    if not destinos:
        return packages
    for i in range(1, total + 1):
        dest = random.choice(destinos)
        packages.append(Package(i, dest))
    return packages

def distribute_round_robin(packages: List[Package], trucks: List):
    """
    Distribuye paquetes round-robin entre lista de trucks respetando la capacidad.
    Devuelve lista de paquetes no asignados.
    """
    unassigned = []
    tcount = len(trucks)
    idx = 0
    for pkg in packages:
        attempts = 0
        loaded = False
        while attempts < tcount:
            truck = trucks[idx % tcount]
            if truck.add_package(pkg):
                loaded = True
                idx += 1
                break
            idx += 1
            attempts += 1
        if not loaded:
            unassigned.append(pkg)
    return unassigned
