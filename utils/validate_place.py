# utils/validate_place.py
import difflib
import unicodedata
from typing import Tuple, Optional

def normalize_text(s: str) -> str:
    s = s.strip()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return s

def validate_place(user_city: str, user_country: str, ors_client, max_attempts: int = 3) -> Optional[Tuple[str, str, Tuple[float, float]]]:
    """
    Valida ciudad, país. Si hay ORS client intenta geocodificar.
    Retorna (city_title, country_title, (lon, lat)) o None si falla.
    """
    city_raw = normalize_text(user_city)
    country_raw = normalize_text(user_country)
    query = f"{city_raw}, {country_raw}"
    attempts = 0
    local_cities = ["Ibague", "Armenia", "Pereira", "Manizales", "Medellin", "Bogota", "Cali"]

    while attempts < max_attempts:
        attempts += 1
        try:
            if ors_client and getattr(ors_client, "api_key", None):
                lon, lat = ors_client.geocode(query)
                print(f"✅ Ubicación encontrada: {query} -> (lon={lon:.5f}, lat={lat:.5f})")
                return (city_raw.title(), country_raw.title(), (lon, lat))
            else:
                # modo offline: dar sugerencias locales
                candidates = difflib.get_close_matches(city_raw.title(), local_cities, n=3, cutoff=0.6)
                if not candidates:
                    print("⚠️ No hay ORS disponible ni coincidencias locales.")
                    manual = input("¿Deseas ingresar coordenadas manuales? (s/n): ").strip().lower()
                    if manual == 's':
                        lon = float(input("Longitud (ej -75.2): ").strip())
                        lat = float(input("Latitud (ej 4.6): ").strip())
                        return (city_raw.title(), country_raw.title(), (lon, lat))
                    else:
                        city_raw = normalize_text(input("Reingresa ciudad: "))
                        country_raw = normalize_text(input("Reingresa país: "))
                        query = f"{city_raw}, {country_raw}"
                        continue
                else:
                    print("Sugerencias locales encontradas:")
                    for i, c in enumerate(candidates, 1):
                        print(f"  {i}. {c}")
                    choice = input("Selecciona número (o '0' para reingresar): ").strip()
                    if choice.isdigit() and 1 <= int(choice) <= len(candidates):
                        chosen = candidates[int(choice)-1]
                        print(f"Has seleccionado: {chosen}. Ingresa coordenadas manuales para modo offline.")
                        lon = float(input("Longitud (ej -75.2): ").strip())
                        lat = float(input("Latitud (ej 4.6): ").strip())
                        return (chosen, country_raw.title(), (lon, lat))
                    else:
                        city_raw = normalize_text(input("Reingresa ciudad: "))
                        country_raw = normalize_text(input("Reingresa país: "))
                        query = f"{city_raw}, {country_raw}"
                        continue
        except Exception as e:
            print(f"⚠️ Error al validar con ORS (intento {attempts}/{max_attempts}): {e}")
            if attempts < max_attempts:
                city_raw = normalize_text(input("Reingresa ciudad (o Enter para cancelar): ") or city_raw)
                country_raw = normalize_text(input("Reingresa país (o Enter para cancelar): ") or country_raw)
                query = f"{city_raw}, {country_raw}"
                continue
            else:
                print("Se alcanzó número máximo de intentos.")
                return None
    return None
