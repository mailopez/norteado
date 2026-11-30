import flet as ft

from src.ui import tema
from src.ui.componentes.mascota import mascota


def vista_bienvenida(app):
    campo = ft.TextField(
        value=app.perfil.nombre or "", hint_text="¿Cómo te llamas?", autofocus=True,
        text_align=ft.TextAlign.CENTER, bgcolor=tema.BLANCO,
        border={
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                side=ft.BorderSide(color=ft.Colors.TRANSPARENT), border_radius=14),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                side=ft.BorderSide(width=2, color=tema.NEGRO), border_radius=14),
        },
        text_style=ft.TextStyle(size=16, weight=ft.FontWeight.W_600), max_length=20,
        counter=ft.Text(""), on_submit=lambda e: entrar(e),
    )

    def entrar(e):
        nombre = (campo.value or "").strip()
        if not nombre:
            app.aviso("Escribe tu nombre para empezar")
            return
        app.perfil.guardar_nombre(nombre)
        app.ir_a("inicio")

    cabecera = ft.Column([
        tema.logo(56),
        ft.Text("NORTEADO", size=30, font_family=tema.LETRA_CURSIVA, weight=ft.FontWeight.W_800,
                color=tema.NEGRO, style=ft.TextStyle(letter_spacing=4)),
        tema.antetitulo("Monterrey en movimiento"),
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6)

    eslogan = ft.Text(spans=[
        ft.TextSpan("Tu viaje, ", ft.TextStyle(size=26, font_family=tema.LETRA_CURSIVA, italic=True,
                                               color=ft.Colors.WHITE)),
        ft.TextSpan("tu metro.", ft.TextStyle(size=26, font_family=tema.LETRA_CURSIVA, italic=True,
                                                color=tema.AMARILLO)),
    ], text_align=ft.TextAlign.CENTER)

    formulario = ft.Container(ft.Column([
        eslogan,
        campo,
        tema.boton_negro("Entrar", entrar),
    ], spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        padding=ft.Padding.only(left=32, right=32, top=56, bottom=32))

    return ft.Container(ft.Stack([
        # el circulo coral de abajo
        ft.Container(width=900, height=900, border_radius=450, bgcolor=tema.CORAL,
                     left=-255, bottom=-610),
        ft.Container(ft.Icon(ft.Icons.AUTO_AWESOME, size=30, color=tema.CORAL), left=40, top=150),
        ft.Container(ft.Text("+", size=44, color=tema.NEGRO), right=40, top=110),
        ft.Container(ft.Column([
            ft.Container(cabecera, padding=ft.Padding.only(top=40)),
            mascota("saludo", alto=260),
            formulario,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN), left=0, right=0, top=0, bottom=0),
    ], expand=True), bgcolor=tema.AMARILLO, expand=True)
