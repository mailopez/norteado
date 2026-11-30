import json
from pathlib import Path

# la carpeta datos esta dos niveles por encima de este archivo
RUTA_DATOS = Path(__file__).resolve().parents[2] / "datos"


def leer(nombre_archivo):
    ruta_completa = RUTA_DATOS / nombre_archivo
    f = open(ruta_completa, encoding="utf-8")
    datos = json.load(f)
    f.close()
    return datos


def cargar_estaciones():
    # lo guardamos como diccionario para buscar por nombre
    contenido = leer("estaciones.json")
    lista = contenido["estaciones"]

    resultado = {}
    for e in lista:
        nombre_estacion = e["nombre"]
        resultado[nombre_estacion] = e

    return resultado


def cargar_horarios():
    return leer("horarios.json")
