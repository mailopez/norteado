import math

# datos de metrorrey: con lluvia los trenes van como mucho a 50 km/h (cuestionario de lluvias 2019)
# y normalmente a 80, acelerando y frenando a 1 m/s2 (especificacion de los trenes MR-2014-001)
VELOCIDAD_NORMAL_KMH = 80
VELOCIDAD_LLUVIA_KMH = 50
ACELERACION = 1.0
FRENADO = 1.0


def segundos_tramo(metros, velocidad_kmh, aceleracion, frenado):
    # el tren arranca, acelera hasta la velocidad maxima, sigue a esa velocidad y frena
    v = velocidad_kmh / 3.6
    distancia_acelerar_frenar = v ** 2 / (2 * aceleracion) + v ** 2 / (2 * frenado)
    if metros >= distancia_acelerar_frenar:
        return v / aceleracion + v / frenado + (metros - distancia_acelerar_frenar) / v
    # el tramo es tan corto que no le da tiempo a llegar a la maxima
    v_pico = math.sqrt(2 * metros * aceleracion * frenado / (aceleracion + frenado))
    return v_pico / aceleracion + v_pico / frenado


def minutos_extra_lluvia(metros):
    # lo que se tarda de mas en un tramo yendo como mucho a 50 en vez de a 80
    normal = segundos_tramo(metros, VELOCIDAD_NORMAL_KMH, ACELERACION, FRENADO)
    lluvia = segundos_tramo(metros, VELOCIDAD_LLUVIA_KMH, ACELERACION, FRENADO)
    return (lluvia - normal) / 60
