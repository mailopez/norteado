import flet as ft

# colores de los diseños
CREMA = "#F6EFE6"
CREMA_OSCURO = "#ECE4D9"
BLANCO = "#FFFDF9"
NEGRO = "#151515"
GRIS = "#7A7369"
CORAL = "#EE4D3A"
ROSA = "#F4A9C6"
AMARILLO = "#F7C843"
AZUL = "#1E88E5"
LILA = "#DCD6F7"

COLOR_LINEA = {1: "#F7C843", 2: "#7ACBA8", 3: "#EE4D3A"}

# las letras estan en assets/fuentes
FUENTES = {
    "Inter": "fuentes/Inter.ttf",
    "Playfair": "fuentes/PlayfairDisplay-Italic.ttf",
}
LETRA = "Inter"
LETRA_CURSIVA = "Playfair"

RADIO = 28


def crear_tema():
    return ft.Theme(color_scheme_seed=CORAL, font_family=LETRA)


def titulo(normal, cursiva, tamano=32, final=""):
    # el titulo con un trozo en cursiva, como Hola, Mai
    return ft.Text(spans=[
        ft.TextSpan(normal, ft.TextStyle(size=tamano, weight=ft.FontWeight.W_800, color=NEGRO)),
        ft.TextSpan(cursiva, ft.TextStyle(size=tamano, font_family=LETRA_CURSIVA,
                                         italic=True, color=CORAL)),
        ft.TextSpan(final, ft.TextStyle(size=tamano, weight=ft.FontWeight.W_800, color=NEGRO)),
    ])


def antetitulo(texto, color=NEGRO):
    # texto pequeño en mayusculas
    return ft.Text(texto.upper(), size=11, weight=ft.FontWeight.W_700, color=color,
                   style=ft.TextStyle(letter_spacing=1.5))


def logo(tamano=44, al_pulsar=None):
    # la N de norteado
    return ft.Container(
        ft.Text("N", size=tamano * 0.45, font_family=LETRA_CURSIVA, weight=ft.FontWeight.W_800,
                color=NEGRO),
        width=tamano, height=tamano, border_radius=tamano / 2, bgcolor=AMARILLO,
        alignment=ft.Alignment.CENTER,
        shadow=ft.BoxShadow(blur_radius=14, color="#40F7C843", offset=ft.Offset(0, 4)),
        on_click=al_pulsar,
    )


def cabecera(antes, normal, cursiva, final="", derecha=None):
    return ft.Row(
        [ft.Column([antetitulo(antes), titulo(normal, cursiva, final=final)], spacing=2),
         derecha or logo()],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )


def chip_linea(numero, tamano=28, borde=False):
    return ft.Container(
        ft.Text(f"L{numero}", size=tamano * 0.36, weight=ft.FontWeight.W_700, color=NEGRO),
        width=tamano, height=tamano, border_radius=tamano / 2,
        bgcolor=BLANCO if borde else COLOR_LINEA[numero],
        border=ft.Border.all(2, NEGRO) if borde else None,
        alignment=ft.Alignment.CENTER,
    )


def etiqueta(texto, fondo=CREMA_OSCURO, color=GRIS):
    return ft.Container(ft.Text(texto, size=11, weight=ft.FontWeight.W_600, color=color),
                        bgcolor=fondo, border_radius=20, padding=ft.Padding.symmetric(vertical=5, horizontal=10))


def pastilla(texto, activa, al_pulsar, icono=None):
    # boton que se puede marcar (preferencias y hora)
    color = NEGRO if activa else GRIS
    contenido = [ft.Text(texto, size=11, weight=ft.FontWeight.W_600, color=color)]
    if icono:
        contenido.insert(0, ft.Icon(icono, size=13, color=color))
    return ft.Container(ft.Row(contenido, spacing=4, tight=True),
                        bgcolor=LILA if activa else CREMA_OSCURO, border_radius=20,
                        padding=ft.Padding.symmetric(vertical=6, horizontal=10), on_click=al_pulsar)


def boton_negro(texto, al_pulsar, icono=ft.Icons.ARROW_FORWARD):
    return ft.Container(
        ft.Row([ft.Text(texto, color=ft.Colors.WHITE, weight=ft.FontWeight.W_700),
                ft.Icon(icono, color=ft.Colors.WHITE)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        bgcolor=NEGRO, border_radius=14, padding=ft.Padding.symmetric(vertical=12, horizontal=18),
        on_click=al_pulsar,
    )


def tarjeta(contenido, fondo=BLANCO, padding=20, alto=None):
    return ft.Container(
        content=contenido, bgcolor=fondo, border_radius=RADIO, padding=padding, height=alto,
        shadow=ft.BoxShadow(blur_radius=18, color="#14000000", offset=ft.Offset(0, 6)),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )
