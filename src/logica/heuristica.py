import math

# km/h, el tramo mas rapido de los datos (los angeles - hospital metropolitano) va a 74.5 asi que con 75 nunca nos pasamos
VELOCIDAD_MAX_KMH = 75


def heuristica(redMetro, estacion1, estacion2):
    lat1 = redMetro.nodes[estacion1]["latitud"]
    lat2 = redMetro.nodes[estacion2]["latitud"]
    long1 = redMetro.nodes[estacion1]["longitud"]
    long2 = redMetro.nodes[estacion2]["longitud"]

    # usamos la formula para calcular la distancia entre dos coordenadas geograficas
    d_lat = math.radians(lat2 - lat1)
    d_long = math.radians(long2 - long1) * math.cos(math.radians((lat1 + lat2) / 2))
    distancia = 6371 * math.sqrt(d_lat ** 2 + d_long ** 2)

    #convertimos la distancia a minutos, con la velocidad maxima
    return (60 / VELOCIDAD_MAX_KMH) * distancia
