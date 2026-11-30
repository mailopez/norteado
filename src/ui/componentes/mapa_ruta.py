import math
from pathlib import Path

import flet as ft
import flet.canvas as cv

from src.logica.cargador_datos import cargar_estaciones, leer
from src.ui import tema
from src.ui.componentes.mascota import mascota

COORDENADAS = {nombre: (e["lat"], e["lon"]) for nombre, e in cargar_estaciones().items()}
LINEAS = leer("lineas.json")["lineas"]
FONDO_MAPA = Path(__file__).resolve().parents[3] / "assets" / "mapa" / "fondo.png"

# margenes en pixeles: con toda la red y con zoom en la ruta
MARGEN = 20
MARGEN_RUTA_X = 70
MARGEN_RUTA_Y = 150
ZOOM_MAXIMO = 3.5
PUMA = 62
ALTO_ETIQUETA = 24


# pasar de lat/lon a pixeles

def a_plano(nombre):
    # cos(latitud) para que no salga estirado y la y al reves porque en pantalla va hacia abajo
    lat, lon = COORDENADAS[nombre]
    return lon * math.cos(math.radians(25.7)), -lat


def proyeccion(ruta, ancho, alto):
    # devuelve una funcion nombre -> (x, y), con zoom en la ruta si la hay
    def caja(nombres):
        puntos = [a_plano(n) for n in nombres]
        xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
        return min(xs), min(ys), max(xs), max(ys)

    x0, y0, x1, y1 = caja(COORDENADAS)
    escala_red = min((ancho - 2 * MARGEN) / (x1 - x0), (alto - 2 * MARGEN) / (y1 - y0))
    escala, centro = escala_red, ((x0 + x1) / 2, (y0 + y1) / 2)

    if ruta:
        rx0, ry0, rx1, ry1 = caja([p.estacion for p in ruta.paradas])
        escala_ruta = min((ancho - 2 * MARGEN_RUTA_X) / max(rx1 - rx0, 1e-6),
                          (alto - 2 * MARGEN_RUTA_Y) / max(ry1 - ry0, 1e-6))
        escala = min(max(escala_ruta, escala_red), escala_red * ZOOM_MAXIMO)
        centro = ((rx0 + rx1) / 2, (ry0 + ry1) / 2)

    def punto(nombre):
        x, y = a_plano(nombre)
        return ancho / 2 + (x - centro[0]) * escala, alto / 2 + (y - centro[1]) * escala

    return punto


# dibujar las lineas

def pincel(color, grosor=1, relleno=False):
    return ft.Paint(color=color, stroke_width=grosor, stroke_cap=ft.StrokeCap.ROUND,
                    stroke_join=ft.StrokeJoin.ROUND,
                    style=ft.PaintingStyle.FILL if relleno else ft.PaintingStyle.STROKE)


def trazo(puntos, brocha):
    (x0, y0), resto = puntos[0], puntos[1:]
    return cv.Path([cv.Path.MoveTo(x0, y0), *[cv.Path.LineTo(x, y) for x, y in resto]], paint=brocha)


def partir_por_lineas(ruta, punto):
    # la ruta en trozos, uno por cada linea
    trozos = []
    for a, b in zip(ruta.paradas, ruta.paradas[1:]):
        if not trozos or trozos[-1][0] != b.linea:
            trozos.append((b.linea, [punto(a.estacion)]))
        trozos[-1][1].append(punto(b.estacion))
    return trozos


def dibujo(ruta, punto):
    figuras = []
    # toda la red (mas clarita si hay ruta)
    opacidad = 0.7 if ruta else 1
    for linea in LINEAS:
        puntos = [punto(n) for n in linea["estaciones"]]
        figuras.append(trazo(puntos, pincel(ft.Colors.with_opacity(0.85, tema.BLANCO), 14)))
    for linea in LINEAS:
        puntos = [punto(n) for n in linea["estaciones"]]
        figuras.append(trazo(puntos, pincel(ft.Colors.with_opacity(opacidad, linea["color"]), 9)))
        for x, y in puntos:
            figuras.append(cv.Circle(x, y, 3, pincel(tema.BLANCO, relleno=True)))
    if not ruta:
        return figuras

    # la ruta con borde negro
    tramos = partir_por_lineas(ruta, punto)
    for _, puntos in tramos:
        figuras.append(trazo(puntos, pincel(tema.NEGRO, 18)))
    for linea, puntos in tramos:
        figuras.append(trazo(puntos, pincel(tema.COLOR_LINEA[linea], 12)))
    for parada in ruta.paradas:
        x, y = punto(parada.estacion)
        figuras.append(cv.Circle(x, y, 4, pincel(tema.BLANCO, relleno=True)))
    for parada in [ruta.paradas[0], *ruta.transbordos, ruta.paradas[-1]]:
        x, y = punto(parada.estacion)
        color = tema.CORAL if parada is ruta.paradas[-1] else tema.BLANCO
        figuras.append(cv.Circle(x, y, 12, pincel(tema.NEGRO, relleno=True)))
        figuras.append(cv.Circle(x, y, 8, pincel(color, relleno=True)))
    return figuras


# poner los nombres y el puma sin que se pisen

def se_pisan(a, b, holgura=3):
    # rectangulos (izquierda, arriba, ancho, alto)
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw + holgura and bx < ax + aw + holgura and ay < by + bh + holgura and by < ay + ah + holgura


def obstaculos_ruta(ruta, punto):
    # cajitas por toda la ruta para no taparla
    cajas = []
    for _, puntos in partir_por_lineas(ruta, punto):
        for (xa, ya), (xb, yb) in zip(puntos, puntos[1:]):
            pasos = max(1, int(math.dist((xa, ya), (xb, yb)) // 10))
            for i in range(pasos + 1):
                x, y = xa + (xb - xa) * i / pasos, ya + (yb - ya) * i / pasos
                cajas.append((x - 9, y - 9, 18, 18))
    for parada in [ruta.paradas[0], *ruta.transbordos, ruta.paradas[-1]]:
        x, y = punto(parada.estacion)
        cajas.append((x - 13, y - 13, 26, 26))
    return cajas


def buscar_hueco(x, y, w, h, distancias, ocupado, ancho, alto, margen_arriba=0):
    # prueba sitios alrededor de (x, y) cada vez mas lejos hasta que uno este libre
    candidatos = []
    for d in distancias:
        candidatos += [
            (x + d, y - h / 2), (x - d - w, y - h / 2),
            (x - w / 2, y - d - h), (x - w / 2, y + d),
            (x + d * 0.7, y - d * 0.7 - h), (x - d * 0.7 - w, y + d * 0.7),
            (x + d * 0.7, y + d * 0.7), (x - d * 0.7 - w, y - d * 0.7 - h),
        ]
    dentro = [(i, a) for i, a in candidatos
              if 4 <= i and i + w <= ancho - 4 and margen_arriba <= a and a + h <= alto - 60]
    for i, a in dentro:
        if not any(se_pisan((i, a, w, h), r) for r in ocupado):
            return i, a
    return dentro[0] if dentro else (x + 14, y - h / 2)


def etiqueta(texto, izquierda, arriba, oscura=False):
    return ft.Container(
        ft.Text(texto, size=11, weight=ft.FontWeight.W_700,
                color=tema.BLANCO if oscura else tema.NEGRO, no_wrap=True),
        bgcolor=tema.NEGRO if oscura else tema.BLANCO, border_radius=12,
        border=ft.Border.all(1.4, tema.NEGRO),
        padding=ft.Padding.symmetric(horizontal=9, vertical=4),
        left=izquierda, top=arriba,
    )


# el mapa entero

def mapa_ruta(ruta, ancho, alto):
    # el fondo va dentro del InteractiveViewer para que tambien haga zoom
    punto = proyeccion(ruta, ancho, alto)
    capas = []
    if FONDO_MAPA.exists():
        capas.append(ft.Image(src="mapa/" + FONDO_MAPA.name, width=ancho, height=alto, fit=ft.BoxFit.COVER))
    capas.append(cv.Canvas(dibujo(ruta, punto), width=ancho, height=alto))

    if ruta:
        salida, llegada = ruta.paradas[0], ruta.paradas[-1]
        ocupado = obstaculos_ruta(ruta, punto)
        arriba_libre = 70  # por los botones

        etiquetas = []
        for parada in [salida, llegada, *ruta.transbordos]:
            x, y = punto(parada.estacion)
            w = len(parada.estacion) * 6.9 + 22
            izq, arr = buscar_hueco(x, y, w, ALTO_ETIQUETA, (16, 30, 46), ocupado, ancho, alto, arriba_libre)
            ocupado.append((izq, arr, w, ALTO_ETIQUETA))
            etiquetas.append(etiqueta(parada.estacion, izq, arr, oscura=parada is llegada))

        # el puma al lado de la salida
        x, y = punto(salida.estacion)
        w_puma = PUMA * 0.85
        izq, arr = buscar_hueco(x, y, w_puma, PUMA, (26, 44, 64), ocupado, ancho, alto, arriba_libre)
        capas.append(ft.Container(mascota("caminando", alto=PUMA), left=izq, top=arr))
        capas += etiquetas

    todo = ft.Stack(capas, width=ancho, height=alto, clip_behavior=ft.ClipBehavior.HARD_EDGE)
    return ft.InteractiveViewer(todo, min_scale=1, max_scale=4, boundary_margin=0)


def leyenda():
    def chip(numero):
        return ft.Row([ft.Container(width=16, height=7, border_radius=4, bgcolor=tema.COLOR_LINEA[numero]),
                       ft.Text(f"L{numero}", size=11, weight=ft.FontWeight.W_600, color=tema.NEGRO)], spacing=4)
    return ft.Container(
        ft.Row([chip(1), chip(2), chip(3),
                ft.Icon(ft.Icons.PINCH_OUTLINED, size=14, color=tema.GRIS)], spacing=10, tight=True),
        bgcolor=tema.BLANCO, border_radius=16, border=ft.Border.all(1.2, tema.NEGRO),
        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
    )
