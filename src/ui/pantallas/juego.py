import asyncio
import math
import random

import flet as ft
import flet.canvas as cv

from src.ui import tema

# tamaño del tablero (para que quepa en el movil)
ANCHO = 360
ALTO = 440
BLOQUE = 20
VELOCIDAD = 135  # milisegundos entre movimiento y movimiento

# teclas que se pueden usar: las flechas o wasd
TECLAS = {"Arrow Left": "izquierda", "Arrow Right": "derecha", "Arrow Up": "arriba", "Arrow Down": "abajo",
          "A": "izquierda", "D": "derecha", "W": "arriba", "S": "abajo"}
CONTRARIA = {"izquierda": "derecha", "derecha": "izquierda", "arriba": "abajo", "abajo": "arriba"}


def pincel(color, grosor=1, relleno=True):
    return ft.Paint(color=color, stroke_width=grosor,
                    style=ft.PaintingStyle.FILL if relleno else ft.PaintingStyle.STROKE)


def rectangulo(x1, y1, x2, y2, color, borde=None):
    # rectangulo dando las dos esquinas, con borde si se le pasa color
    figuras = [cv.Rect(x1, y1, x2 - x1, y2 - y1, paint=pincel(color))]
    if borde:
        figuras.append(cv.Rect(x1, y1, x2 - x1, y2 - y1, paint=pincel(borde, relleno=False)))
    return figuras


def ovalo(x1, y1, x2, y2, color):
    return cv.Oval(x1, y1, x2 - x1, y2 - y1, paint=pincel(color))


class Juego:
    def __init__(self, app):
        self.app = app
        self.canvas = cv.Canvas(width=ANCHO, height=ALTO)
        self.abierto = True  # al salir de la pantalla se pone a False y para el bucle
        self.figuras = []

    def empezar(self):
        self.direccion = "derecha"
        self.siguiente_direccion = "derecha"
        self.vivo = True
        self.tacos = 0
        # el tren empieza en el centro: locomotora y 2 vagones
        x = ANCHO // 2 // BLOQUE * BLOQUE
        y = ALTO // 2 // BLOQUE * BLOQUE
        self.tren = [[x, y], [x - BLOQUE, y], [x - 2 * BLOQUE, y]]
        self.taco = self.nuevo_taco()
        # no arranca hasta que pulsas una flecha, si no se choca antes de empezar
        self.en_marcha = False
        self.dibujar()

    def nuevo_taco(self):
        # en un sitio donde no este el tren
        while True:
            x = random.randrange(0, ANCHO, BLOQUE)
            y = random.randrange(0, ALTO, BLOQUE)
            if [x, y] not in self.tren:
                return [x, y]

    def girar(self, direccion):
        # no se puede dar media vuelta
        if not self.vivo or direccion == CONTRARIA[self.direccion]:
            return
        self.siguiente_direccion = direccion
        if not self.en_marcha:
            self.en_marcha = True
            self.app.page.run_task(self.bucle)

    def reiniciar(self):
        if not self.vivo:
            self.empezar()
            self.canvas.update()

    def mover(self):
        self.direccion = self.siguiente_direccion
        x, y = self.tren[0]
        if self.direccion == "izquierda":
            x -= BLOQUE
        elif self.direccion == "derecha":
            x += BLOQUE
        elif self.direccion == "arriba":
            y -= BLOQUE
        else:
            y += BLOQUE

        # si se sale del tablero o se choca con un vagon se acaba
        if x < 0 or x >= ANCHO or y < 0 or y >= ALTO or [x, y] in self.tren:
            self.vivo = False
            return

        self.tren.insert(0, [x, y])
        # si coge un taco gana un vagon (no se quita el ultimo)
        if [x, y] == self.taco:
            self.tacos += 1
            self.taco = self.nuevo_taco()
        else:
            self.tren.pop()

    def dibujar_vias(self):
        self.figuras += rectangulo(0, 0, ANCHO, ALTO, "#141619")
        for x in range(0, ANCHO, BLOQUE):
            self.figuras.append(cv.Line(x, 0, x, ALTO, paint=pincel("#1d2024", relleno=False)))
        for y in range(0, ALTO, BLOQUE):
            self.figuras.append(cv.Line(0, y, ANCHO, y, paint=pincel("#1d2024", relleno=False)))

    def dibujar_taco(self, x, y):
        # carne
        self.figuras.append(ovalo(x + 3, y + 3, x + BLOQUE - 3, y + 12, "#7b3f00"))
        # lechuga
        puntos = [(x + 3, y + 8), (x + 7, y + 6), (x + 11, y + 9), (x + 15, y + 6), (x + 17, y + 8)]
        for (xa, ya), (xb, yb) in zip(puntos, puntos[1:]):
            self.figuras.append(cv.Line(xa, ya, xb, yb, paint=pincel("#32cd32", 2, relleno=False)))
        # tomate
        self.figuras += rectangulo(x + 6, y + 6, x + 8, y + 8, "#ff2400")
        self.figuras += rectangulo(x + 12, y + 7, x + 14, y + 9, "#ff2400")
        # tortilla: medio circulo (los angulos van en radianes)
        for color, relleno in (("#f4c430", True), ("#d49b00", False)):
            self.figuras.append(cv.Arc(x + 1, y + 2, BLOQUE - 2, BLOQUE + 4, start_angle=math.pi,
                                       sweep_angle=math.pi, use_center=True, paint=pincel(color, relleno=relleno)))

    def dibujar_tren(self):
        for i, (x, y) in enumerate(self.tren):
            if i == 0:
                # locomotora azul con el cristal y los faros hacia donde va
                self.figuras += rectangulo(x + 1, y + 1, x + BLOQUE - 1, y + BLOQUE - 1, "#0055a4", "#ffffff")
                if self.direccion == "derecha":
                    self.figuras += rectangulo(x + 12, y + 4, x + 17, y + 16, "#87cefa")
                    faros = [(x + 16, y + 3), (x + 16, y + 14)]
                elif self.direccion == "izquierda":
                    self.figuras += rectangulo(x + 3, y + 4, x + 8, y + 16, "#87cefa")
                    faros = [(x + 1, y + 3), (x + 1, y + 14)]
                elif self.direccion == "arriba":
                    self.figuras += rectangulo(x + 4, y + 3, x + 16, y + 8, "#87cefa")
                    faros = [(x + 3, y + 1), (x + 14, y + 1)]
                else:
                    self.figuras += rectangulo(x + 4, y + 12, x + 16, y + 17, "#87cefa")
                    faros = [(x + 3, y + 16), (x + 14, y + 16)]
                for fx, fy in faros:
                    self.figuras.append(ovalo(fx, fy, fx + 3, fy + 3, "#fff200"))
                continue

            # enganche entre este vagon y el de delante
            ax, ay = self.tren[i - 1]
            mx = (x + ax) // 2 + BLOQUE // 2
            my = (y + ay) // 2 + BLOQUE // 2
            self.figuras += rectangulo(mx - 4, my - 4, mx + 4, my + 4, "#333333")
            # vagon gris con franja azul y 4 ventanas
            self.figuras += rectangulo(x + 1, y + 1, x + BLOQUE - 1, y + BLOQUE - 1, "#d9dde2", "#8c929a")
            self.figuras += rectangulo(x + 2, y + 9, x + BLOQUE - 2, y + 11, "#0055a4")
            for vx, vy in ((4, 4), (12, 4), (4, 13), (12, 13)):
                self.figuras += rectangulo(x + vx, y + vy, x + vx + 4, y + vy + 3, "#ffe066")

    def escribir(self, y, texto, color, tamano, negrita=False):
        # texto centrado en el tablero
        estilo = ft.TextStyle(color=color, size=tamano,
                              weight=ft.FontWeight.W_800 if negrita else ft.FontWeight.W_500)
        self.figuras.append(cv.Text(ANCHO // 2, y, texto, style=estilo, alignment=ft.Alignment.CENTER))

    def dibujar(self):
        self.figuras = []
        self.dibujar_vias()
        self.dibujar_taco(*self.taco)
        self.dibujar_tren()
        self.figuras.append(cv.Text(12, 10, f"Tacos: {self.tacos}  |  Vagones: {len(self.tren)}",
                                    style=ft.TextStyle(color="white", size=13, weight=ft.FontWeight.W_700)))
        if not self.en_marcha:
            self.escribir(ALTO // 2 + 60, "Pulsa una flecha para arrancar", "#aaaaaa", 13)
        self.canvas.shapes = self.figuras

    def dibujar_fin(self):
        self.figuras += rectangulo(ANCHO // 2 - 165, ALTO // 2 - 65, ANCHO // 2 + 165, ALTO // 2 + 75,
                                   "#0f1114", "#0055a4")
        self.escribir(ALTO // 2 - 35, "¡DESCARRILAMIENTO!", "#ff4d4d", 22, negrita=True)
        self.escribir(ALTO // 2 + 5, f"Tacos recogidos: {self.tacos} ({len(self.tren)} vagones)", "white", 12)
        self.escribir(ALTO // 2 + 40, "Pulsa R o el botón negro para reiniciar", "#aaaaaa", 11)
        self.canvas.shapes = self.figuras

    async def bucle(self):
        # cada VELOCIDAD ms se mueve el tren y se vuelve a pintar
        while self.vivo and self.abierto:
            await asyncio.sleep(VELOCIDAD / 1000)
            if not self.abierto:
                return
            self.mover()
            if self.vivo:
                self.dibujar()
            else:
                self.dibujar_fin()
            self.canvas.update()


def vista_juego(app):
    juego = Juego(app)

    def tecla(e):
        if e.key == "R":
            juego.reiniciar()
        elif e.key in TECLAS:
            juego.girar(TECLAS[e.key])

    def salir(e):
        juego.abierto = False
        app.page.on_keyboard_event = None
        app.ir_a("inicio")

    app.page.on_keyboard_event = tecla

    # flechas en la pantalla para jugar en el movil
    def flecha(icono, direccion):
        return ft.Container(ft.Icon(icono, color=tema.NEGRO, size=26), width=58, height=58, border_radius=29,
                            bgcolor=tema.AMARILLO, border=ft.Border.all(1.2, tema.NEGRO),
                            alignment=ft.Alignment.CENTER, on_click=lambda e: juego.girar(direccion))

    reiniciar = ft.Container(ft.Icon(ft.Icons.REPLAY, color=tema.BLANCO, size=22), width=46, height=46,
                             border_radius=23, bgcolor=tema.NEGRO, alignment=ft.Alignment.CENTER,
                             on_click=lambda e: juego.reiniciar(), tooltip="Reiniciar")
    mando = ft.Column([
        flecha(ft.Icons.KEYBOARD_ARROW_UP, "arriba"),
        ft.Row([flecha(ft.Icons.KEYBOARD_ARROW_LEFT, "izquierda"), reiniciar,
                flecha(ft.Icons.KEYBOARD_ARROW_RIGHT, "derecha")],
               alignment=ft.MainAxisAlignment.CENTER, spacing=14),
        flecha(ft.Icons.KEYBOARD_ARROW_DOWN, "abajo"),
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)

    volver = ft.Container(ft.Icon(ft.Icons.ARROW_BACK, color=tema.NEGRO, size=22), width=42, height=42,
                          border_radius=21, bgcolor=tema.BLANCO, border=ft.Border.all(1.2, tema.NEGRO),
                          alignment=ft.Alignment.CENTER, on_click=salir, tooltip="Volver")
    cabecera = ft.Row([volver, ft.Column([tema.antetitulo("Minijuego"), tema.titulo("Metro ", "taquero", 26)],
                                         spacing=0)], spacing=12)
    tablero = ft.Container(juego.canvas, width=ANCHO, height=ALTO, border_radius=16,
                           clip_behavior=ft.ClipBehavior.HARD_EDGE)

    juego.empezar()
    return ft.Container(ft.Column([cabecera, tablero, mando], spacing=12,
                                  horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=ft.Padding.only(left=15, top=12, right=15), expand=True)
