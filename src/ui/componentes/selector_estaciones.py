import unicodedata
import flet as ft

from src.ui import tema


def normalizar(texto):
    # sin tildes, en minusculas y sin espacios de mas
    sin_tildes = unicodedata.normalize("NFD", texto or "")
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.lower().split())


def buscar_estacion(texto, nombres):
    # la estacion que se ha escrito, o None si no esta claro
    buscado = normalizar(texto)
    if not buscado:
        return None
    exactas = [n for n in nombres if normalizar(n) == buscado]
    if exactas:
        return exactas[0]
    empiezan = [n for n in nombres if normalizar(n).startswith(buscado)]
    if len(empiezan) == 1:
        return empiezan[0]
    contienen = [n for n in nombres if buscado in normalizar(n)]
    return contienen[0] if len(contienen) == 1 else None


def selector_estaciones(etiqueta, color_punto, estaciones, al_elegir):
    # estaciones es {nombre: [lineas]}
    # el desplegable va en fila.data para poder cambiarlo al intercambiar
    opciones = [
        ft.DropdownOption(
            key=nombre, text=nombre,
            leading_icon=ft.Row([tema.chip_linea(n, 22) for n in lineas], spacing=2, tight=True),
        )
        for nombre, lineas in sorted(estaciones.items())
    ]
    desplegable = ft.Dropdown(
        options=opciones, editable=True, enable_filter=True,
        hint_text="Elige estación", border=ft.NoInputBorder(), dense=True,
        text_style=ft.TextStyle(size=15, weight=ft.FontWeight.W_700, color=tema.NEGRO),
        content_padding=0, expand=True, menu_height=320,
        on_select=lambda e: al_elegir(e.control.value),
        on_text_change=lambda e: al_elegir(buscar_estacion(e.control.text, estaciones)),
    )
    punto = ft.Container(width=14, height=14, border_radius=7, bgcolor=color_punto,
                         border=ft.Border.all(3, "#33000000"))
    fila = ft.Row([punto, ft.Column([tema.antetitulo(etiqueta), desplegable], spacing=0, expand=True)],
                  spacing=14)
    fila.data = desplegable
    return fila
