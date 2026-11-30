import math


def segundos_tramo(metros, velocidad_kmh, aceleracion, frenado):
    # el tren arranca, acelera hasta la velocidad maxima, sigue a esa velocidad y frena
    v = velocidad_kmh / 3.6
    distancia_acelerar_frenar = v ** 2 / (2 * aceleracion) + v ** 2 / (2 * frenado)
    if metros >= distancia_acelerar_frenar:
        return v / aceleracion + v / frenado + (metros - distancia_acelerar_frenar) / v
    # el tramo es tan corto que no le da tiempo a llegar a la maxima
    v_pico = math.sqrt(2 * metros * aceleracion * frenado / (aceleracion + frenado))
    return v_pico / aceleracion + v_pico / frenado


def minutos_extra_lluvia(metros, datos):
    # lo que se tarda de mas en un tramo yendo como mucho a 50 en vez de a 80
    normal = segundos_tramo(metros, datos["velocidad_normal_kmh"], datos["aceleracion_ms2"], datos["frenado_ms2"])
    lluvia = segundos_tramo(metros, datos["velocidad_lluvia_kmh"], datos["aceleracion_ms2"], datos["frenado_ms2"])
    return (lluvia - normal) / 60
