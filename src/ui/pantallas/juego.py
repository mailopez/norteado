import asyncio
import math
import random

import flet as ft
import flet.canvas as cv

from src.ui import tema

# configuracion (el tablero es mas pequeño que en la version de tkinter para que quepa en el movil)
ANCHO = 360
ALTO = 440
TAMANO_BLOQUE = 20
VELOCIDAD = 135  # milisegundos entre movimientos

# flet llama a las flechas asi, las pasamos a los nombres que usaba tkinter
TECLAS = {"Arrow Left": "Left", "Arrow Right": "Right", "Arrow Up": "Up", "Arrow Down": "Down"}


def _pincel(color, grosor=1, relleno=True):
    return ft.Paint(color=color, stroke_width=grosor,
                    style=ft.PaintingStyle.FILL if relleno else ft.PaintingStyle.STROKE)


def _rect(x1, y1, x2, y2, color, borde=None):
    # como el create_rectangle de tkinter, con las dos esquinas
    figuras = [cv.Rect(x1, y1, x2 - x1, y2 - y1, paint=_pincel(color))]
    if borde:
        figuras.append(cv.Rect(x1, y1, x2 - x1, y2 - y1, paint=_pincel(borde, relleno=False)))
    return figuras


def _ovalo(x1, y1, x2, y2, color):
    return cv.Oval(x1, y1, x2 - x1, y2 - y1, paint=_pincel(color))


class MetroTaqueroGame:
    def __init__(self, app):
        self.app = app
        self.canvas = cv.Canvas(width=ANCHO, height=ALTO)
        self.abierto = True     # se pone a False al salir de la pantalla para parar el bucle
        self.figuras = []

    def iniciar_juego(self):
        self.direccion = "Right"
        self.siguiente_direccion = "Right"
        self.juego_activo = True
        self.puntuacion = 0

        # posicion inicial (locomotora + 2 vagones)
        inicio_x = (ANCHO // 2 // TAMANO_BLOQUE) * TAMANO_BLOQUE
        inicio_y = (ALTO // 2 // TAMANO_BLOQUE) * TAMANO_BLOQUE
        self.tren = [
            [inicio_x, inicio_y],
            [inicio_x - TAMANO_BLOQUE, inicio_y],
            [inicio_x - 2 * TAMANO_BLOQUE, inicio_y],
        ]

        self.comida = self.generar_comida()
        # el tren no arranca hasta que pulsas una flecha, si no te choca antes de empezar
        self.en_marcha = False
        self.dibujar()

    def generar_comida(self):
        while True:
            x = random.randrange(0, ANCHO, TAMANO_BLOQUE)
            y = random.randrange(0, ALTO, TAMANO_BLOQUE)
            if [x, y] not in self.tren:
                return [x, y]

    def cambiar_direccion(self, tecla):
        # reiniciar si se perdio
        if not self.juego_activo and tecla.lower() == "r":
            self.iniciar_juego()
            self.canvas.update()
            return

        opuestos = {"Left": "Right", "Right": "Left", "Up": "Down", "Down": "Up"}
        mapeo_wasd = {"a": "Left", "d": "Right", "w": "Up", "s": "Down"}

        nueva_dir = mapeo_wasd.get(tecla.lower(), tecla)

        if nueva_dir in ["Left", "Right", "Up", "Down"]:
            if opuestos.get(nueva_dir) != self.direccion:
                self.siguiente_direccion = nueva_dir
                if not self.en_marcha and self.juego_activo:
                    self.en_marcha = True
                    self.app.page.run_task(self.bucle_juego)

    def mover_tren(self):
        self.direccion = self.siguiente_direccion
        cabeza_x, cabeza_y = self.tren[0]

        if self.direccion == "Left":
            cabeza_x -= TAMANO_BLOQUE
        elif self.direccion == "Right":
            cabeza_x += TAMANO_BLOQUE
        elif self.direccion == "Up":
            cabeza_y -= TAMANO_BLOQUE
        elif self.direccion == "Down":
            cabeza_y += TAMANO_BLOQUE

        nueva_cabeza = [cabeza_x, cabeza_y]

        # comprobar colisiones con bordes o con otro vagon
        if (
            cabeza_x < 0
            or cabeza_x >= ANCHO
            or cabeza_y < 0
            or cabeza_y >= ALTO
            or nueva_cabeza in self.tren
        ):
            self.juego_activo = False
            return

        self.tren.insert(0, nueva_cabeza)

        # comprobar si recoge un taco (añade un vagon)
        if nueva_cabeza == self.comida:
            self.puntuacion += 1
            self.comida = self.generar_comida()
        else:
            self.tren.pop()

    def dibujar_fondo_vias(self):
        # cuadricula tipo vias/tunel
        self.figuras += _rect(0, 0, ANCHO, ALTO, "#141619")
        for x in range(0, ANCHO, TAMANO_BLOQUE):
            self.figuras.append(cv.Line(x, 0, x, ALTO, paint=_pincel("#1d2024", relleno=False)))
        for y in range(0, ALTO, TAMANO_BLOQUE):
            self.figuras.append(cv.Line(0, y, ANCHO, y, paint=_pincel("#1d2024", relleno=False)))

    def dibujar_taco(self, x, y):
        # carne
        self.figuras.append(_ovalo(x + 3, y + 3, x + TAMANO_BLOQUE - 3, y + 12, "#7b3f00"))
        # lechuga
        puntos = [(x + 3, y + 8), (x + 7, y + 6), (x + 11, y + 9), (x + 15, y + 6), (x + 17, y + 8)]
        for (xa, ya), (xb, yb) in zip(puntos, puntos[1:]):
            self.figuras.append(cv.Line(xa, ya, xb, yb, paint=_pincel("#32cd32", 2, relleno=False)))
        # tomate
        self.figuras += _rect(x + 6, y + 6, x + 8, y + 8, "#ff2400")
        self.figuras += _rect(x + 12, y + 7, x + 14, y + 9, "#ff2400")
        # tortilla (medio circulo de arriba, en flet los angulos van en radianes)
        self.figuras.append(cv.Arc(x + 1, y + 2, TAMANO_BLOQUE - 2, TAMANO_BLOQUE + 4,
                                   start_angle=math.pi, sweep_angle=math.pi, use_center=True,
                                   paint=_pincel("#f4c430")))
        self.figuras.append(cv.Arc(x + 1, y + 2, TAMANO_BLOQUE - 2, TAMANO_BLOQUE + 4,
                                   start_angle=math.pi, sweep_angle=math.pi, use_center=True,
                                   paint=_pincel("#d49b00", relleno=False)))

    def dibujar_metro(self):
        for i, (x, y) in enumerate(self.tren):
            # acople negro entre vagones
            if i > 0:
                prev_x, prev_y = self.tren[i - 1]
                mid_x = (x + prev_x) // 2 + TAMANO_BLOQUE // 2
                mid_y = (y + prev_y) // 2 + TAMANO_BLOQUE // 2
                self.figuras += _rect(mid_x - 4, mid_y - 4, mid_x + 4, mid_y + 4, "#333333")

            if i == 0:
                # cabina del metro (azul y blanca con parabrisas y faros)
                self.figuras += _rect(x + 1, y + 1, x + TAMANO_BLOQUE - 1, y + TAMANO_BLOQUE - 1,
                                      "#0055a4", "#ffffff")
                # parabrisas y luces segun la direccion
                if self.direccion == "Right":
                    self.figuras += _rect(x + 12, y + 4, x + 17, y + 16, "#87cefa")
                    self.figuras.append(_ovalo(x + 16, y + 3, x + 19, y + 6, "#fff200"))
                    self.figuras.append(_ovalo(x + 16, y + 14, x + 19, y + 17, "#fff200"))
                elif self.direccion == "Left":
                    self.figuras += _rect(x + 3, y + 4, x + 8, y + 16, "#87cefa")
                    self.figuras.append(_ovalo(x + 1, y + 3, x + 4, y + 6, "#fff200"))
                    self.figuras.append(_ovalo(x + 1, y + 14, x + 4, y + 17, "#fff200"))
                elif self.direccion == "Up":
                    self.figuras += _rect(x + 4, y + 3, x + 16, y + 8, "#87cefa")
                    self.figuras.append(_ovalo(x + 3, y + 1, x + 6, y + 4, "#fff200"))
                    self.figuras.append(_ovalo(x + 14, y + 1, x + 17, y + 4, "#fff200"))
                elif self.direccion == "Down":
                    self.figuras += _rect(x + 4, y + 12, x + 16, y + 17, "#87cefa")
                    self.figuras.append(_ovalo(x + 3, y + 16, x + 6, y + 19, "#fff200"))
                    self.figuras.append(_ovalo(x + 14, y + 16, x + 17, y + 19, "#fff200"))
            else:
                # vagones de pasajeros (plateados con franja azul y ventanas amarillas)
                self.figuras += _rect(x + 1, y + 1, x + TAMANO_BLOQUE - 1, y + TAMANO_BLOQUE - 1,
                                      "#d9dde2", "#8c929a")
                # franja azul
                self.figuras += _rect(x + 2, y + 9, x + TAMANO_BLOQUE - 2, y + 11, "#0055a4")
                # ventanillas
                self.figuras += _rect(x + 4, y + 4, x + 8, y + 7, "#ffe066")
                self.figuras += _rect(x + 12, y + 4, x + 16, y + 7, "#ffe066")
                self.figuras += _rect(x + 4, y + 13, x + 8, y + 16, "#ffe066")
                self.figuras += _rect(x + 12, y + 13, x + 16, y + 16, "#ffe066")

    def texto(self, x, y, valor, color, tamano, negrita=False):
        estilo = ft.TextStyle(color=color, size=tamano,
                              weight=ft.FontWeight.W_800 if negrita else ft.FontWeight.W_500)
        self.figuras.append(cv.Text(x, y, valor, style=estilo, alignment=ft.Alignment.CENTER))

    def dibujar(self):
        self.figuras = []
        self.dibujar_fondo_vias()

        # taco
        cx, cy = self.comida
        self.dibujar_taco(cx, cy)

        # tren
        self.dibujar_metro()

        # marcador
        self.figuras.append(cv.Text(12, 10, f"Tacos: {self.puntuacion}  |  Vagones: {len(self.tren)}",
                                    style=ft.TextStyle(color="white", size=13, weight=ft.FontWeight.W_700)))
        if not self.en_marcha:
            self.texto(ANCHO // 2, ALTO // 2 + 60, "Pulsa una flecha para arrancar", "#aaaaaa", 13)
        self.canvas.shapes = self.figuras

    def mostrar_game_over(self):
        self.figuras += _rect(ANCHO // 2 - 165, ALTO // 2 - 65, ANCHO // 2 + 165, ALTO // 2 + 75,
                              "#0f1114", "#0055a4")
        self.texto(ANCHO // 2, ALTO // 2 - 35, "¡DESCARRILAMIENTO!", "#ff4d4d", 22, negrita=True)
        self.texto(ANCHO // 2, ALTO // 2 + 5, f"Tacos recogidos: {self.puntuacion} ({len(self.tren)} vagones)",
                   "white", 12)
        self.texto(ANCHO // 2, ALTO // 2 + 40, "Pulsa R o el botón negro para reiniciar", "#aaaaaa", 11)
        self.canvas.shapes = self.figuras

    async def bucle_juego(self):
        # en tkinter era root.after, aqui es un bucle que espera VELOCIDAD ms entre movimiento y movimiento
        while self.juego_activo and self.abierto:
            await asyncio.sleep(VELOCIDAD / 1000)
            if not self.abierto:
                return
            self.mover_tren()
            if self.juego_activo:
                self.dibujar()
            else:
                self.mostrar_game_over()
            self.canvas.update()


def vista_juego(app):
    juego = MetroTaqueroGame(app)

    def tecla(e):
        juego.cambiar_direccion(TECLAS.get(e.key, e.key))

    def salir(e):
        juego.abierto = False
        app.page.on_keyboard_event = None
        app.ir_a("inicio")

    app.page.on_keyboard_event = tecla

    # flechas en pantalla para jugar en el movil
    def flecha(icono, direccion):
        return ft.Container(ft.Icon(icono, color=tema.NEGRO, size=26), width=58, height=58, border_radius=29,
                            bgcolor=tema.AMARILLO, border=ft.Border.all(1.2, tema.NEGRO),
                            alignment=ft.Alignment.CENTER, on_click=lambda e: juego.cambiar_direccion(direccion))

    reiniciar = ft.Container(ft.Icon(ft.Icons.REPLAY, color=tema.BLANCO, size=22), width=46, height=46,
                             border_radius=23, bgcolor=tema.NEGRO, alignment=ft.Alignment.CENTER,
                             on_click=lambda e: juego.cambiar_direccion("r"), tooltip="Reiniciar")
    mando = ft.Column([
        flecha(ft.Icons.KEYBOARD_ARROW_UP, "Up"),
        ft.Row([flecha(ft.Icons.KEYBOARD_ARROW_LEFT, "Left"), reiniciar,
                flecha(ft.Icons.KEYBOARD_ARROW_RIGHT, "Right")],
               alignment=ft.MainAxisAlignment.CENTER, spacing=14),
        flecha(ft.Icons.KEYBOARD_ARROW_DOWN, "Down"),
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)

    volver = ft.Container(ft.Icon(ft.Icons.ARROW_BACK, color=tema.NEGRO, size=22), width=42, height=42,
                          border_radius=21, bgcolor=tema.BLANCO, border=ft.Border.all(1.2, tema.NEGRO),
                          alignment=ft.Alignment.CENTER, on_click=salir, tooltip="Volver")
    cabecera = ft.Row([volver, ft.Column([tema.antetitulo("Minijuego"), tema.titulo("Metro ", "taquero", 26)],
                                         spacing=0)], spacing=12)

    tablero = ft.Container(juego.canvas, width=ANCHO, height=ALTO, border_radius=16,
                           clip_behavior=ft.ClipBehavior.HARD_EDGE)

    juego.iniciar_juego()
    return ft.Container(ft.Column([cabecera, tablero, mando], spacing=12,
                                  horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=ft.Padding.only(left=15, top=12, right=15), expand=True)
