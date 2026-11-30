import json
import ssl
import time
import urllib.request

import certifi

# el tiempo lo sacamos de open-meteo, es gratis y no pide clave
# coordenadas de zaragoza (centro de monterrey)
LAT = 25.6678
LON = -100.3103
URL = (f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
       "&timezone=America%2FMonterrey")

# codigos de la wmo que son llovizna, lluvia, chubascos o tormenta
CODIGOS_LLUVIA = set(range(51, 68)) | set(range(80, 83)) | set(range(95, 100))

# guardamos las respuestas un rato para no preguntar cada vez
guardado = {}
MINUTOS_GUARDADO = 10


def pedir(parametros):
    clave = parametros
    if clave in guardado and time.time() - guardado[clave][0] < MINUTOS_GUARDADO * 60:
        return guardado[clave][1]
    try:
        # con los certificados de certifi, porque el python del mac a veces no trae los suyos
        contexto = ssl.create_default_context(cafile=certifi.where())
        with urllib.request.urlopen(URL + parametros, timeout=5, context=contexto) as respuesta:
            datos = json.load(respuesta)
    except Exception:
        # sin internet o fecha fuera de rango: la app sigue sin el tiempo
        # y se vuelve a intentar al minuto (si no, cada vez que se pinta inicio esperariamos 5 s)
        guardado[clave] = (time.time() - (MINUTOS_GUARDADO - 1) * 60, None)
        return None
    guardado[clave] = (time.time(), datos)
    return datos


def resumen(codigo, temperatura):
    return {"llueve": codigo in CODIGOS_LLUVIA, "temperatura": round(temperatura)}


def tiempo_ahora():
    # el tiempo que hace ahora mismo en monterrey, o None si no se puede saber
    datos = pedir("&current=weather_code,temperature_2m")
    if datos is None:
        return None
    actual = datos["current"]
    return resumen(actual["weather_code"], actual["temperature_2m"])


def tiempo_en(fecha):
    # el tiempo previsto en monterrey para esa hora (hora de monterrey), o None
    dia = fecha.strftime("%Y-%m-%d")
    datos = pedir(f"&hourly=weather_code,temperature_2m&start_date={dia}&end_date={dia}")
    if datos is None:
        return None
    horas = datos["hourly"]
    return resumen(horas["weather_code"][fecha.hour], horas["temperature_2m"][fecha.hour])
