import flet as ft

from src.ui import tema
from src.ui.componentes.linea_tiempo import linea_tiempo
from src.ui.componentes.mapa_ruta import leyenda, mapa_ruta
from src.ui.componentes.mascota import mascota


def pestanas(app):
    # MI RUTA / MAPA
    def cambiar(clave):
        app.pestana_ruta = clave
        app.ir_a("ruta")

    def boton(texto, clave):
        activa = clave == app.pestana_ruta
        return ft.Container(
            ft.Text(texto, size=11, weight=ft.FontWeight.W_700,
                    color=ft.Colors.WHITE if activa else tema.NEGRO),
            bgcolor=tema.NEGRO if activa else None, border_radius=14, width=74, height=30,
            alignment=ft.Alignment.CENTER, on_click=lambda e: cambiar(clave))
    return ft.Container(ft.Row([boton("MI RUTA", "ruta"), boton("MAPA", "mapa")], spacing=0, tight=True),
                        bgcolor=tema.BLANCO, border_radius=18, padding=3, border=ft.Border.all(1.2, tema.NEGRO))


def tarjeta_viaje(app, ruta):
    chips = []
    for i, linea in enumerate(ruta.lineas):
        if i:
            chips.append(ft.Icon(ft.Icons.ARROW_FORWARD, color=ft.Colors.WHITE, size=16))
        chips.append(tema.chip_linea(linea, 32, borde=True))
    n = len(ruta.transbordos)
    etiquetas = [tema.etiqueta("Sin transbordos" if n == 0 else f"{n} transbordo{'s' * (n > 1)}",
                               ft.Colors.WHITE, tema.NEGRO)]
    if ruta.preferencia == "accesible":
        etiquetas.append(tema.etiqueta("Accesible", ft.Colors.WHITE, tema.NEGRO))
    if app.llueve:
        extra = f"+{app.minutos_lluvia:g} min" if app.minutos_lluvia >= 1 else "<1 min"
        etiquetas.append(tema.etiqueta(f"Lluvia {extra}", ft.Colors.WHITE, tema.AZUL))
    texto = ft.Column([
        tema.antetitulo(f"{ruta.minutos:g} min · {ruta.num_paradas} paradas", ft.Colors.WHITE),
        ft.Divider(height=1, color="#66FFFFFF"),
        ft.Text(spans=[
            ft.TextSpan(ruta.origen + "\n", ft.TextStyle(size=24, color=ft.Colors.WHITE)),
            ft.TextSpan("hasta ", ft.TextStyle(size=24, italic=True, font_family=tema.LETRA_CURSIVA,
                                              color=tema.AMARILLO)),
            ft.TextSpan(ruta.destino, ft.TextStyle(size=24, color=ft.Colors.WHITE)),
        ]),
        ft.Row(chips, spacing=6),
        ft.Row(etiquetas, spacing=6, run_spacing=6, wrap=True),
    ], spacing=8)
    return tema.tarjeta(ft.Stack([
        ft.Container(width=140, height=140, border_radius=70, bgcolor=tema.AMARILLO, right=-40, bottom=-50),
        ft.Container(mascota("caminando", alto=115), right=4, bottom=-4),
        ft.Container(texto, padding=ft.Padding.only(left=18, top=18, right=114, bottom=18)),
    ]), fondo=tema.CORAL, padding=0)


def avisos_ruta(app, ruta):
    avisos = []
    if app.llueve:
        avisos.append(ft.Container(
            ft.Row([ft.Icon(ft.Icons.WATER_DROP, size=16, color=tema.AZUL),
                    ft.Text("Lluvia simulada: el metro va más despacio" if app.simular_lluvia
                            else "Está lloviendo en Monterrey, el metro va más despacio",
                            size=11, color=tema.NEGRO, expand=True)]),
            bgcolor="#DCEBFB", border_radius=12, padding=10))
    if ruta.preferencia == "accesible":
        sin_ascensor = [p.estacion for p in [ruta.paradas[0], *ruta.transbordos, ruta.paradas[-1]]
                        if not p.ascensor]
        if sin_ascensor:
            avisos.append(ft.Container(
                ft.Row([ft.Icon(ft.Icons.STAIRS_OUTLINED, size=16, color=tema.CORAL),
                        ft.Text(f"Sin ascensor en: {', '.join(sin_ascensor)}.", size=11,
                                color=tema.NEGRO, expand=True)]),
                bgcolor="#FDE3DF", border_radius=12, padding=10))
    return avisos


def vista_ruta(app):
    ruta = app.ruta
    if ruta is None:
        volver = ft.IconButton(ft.Icons.ARROW_BACK, icon_color=tema.NEGRO, on_click=lambda e: app.ir_a("inicio"),
                               tooltip="Volver")
        return ft.Container(ft.Column([volver, mascota("saludo", alto=180),
                                       ft.Text("Todavía no has trazado ninguna ruta.", color=tema.GRIS)],
                                      horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=20)

    def alternar_favorito(e):
        queda = app.perfil.alternar_favorito(ruta.origen, ruta.destino)
        app.aviso("Guardada en favoritos" if queda else "Quitada de favoritos")
        app.ir_a("ruta")

    favorito = app.perfil.es_favorito(ruta.origen, ruta.destino)

    def boton_redondo(icono, al_pulsar, color, ayuda):
        return ft.Container(ft.Icon(icono, color=tema.NEGRO, size=22), width=42, height=42, border_radius=21,
                            bgcolor=color, border=ft.Border.all(1.2, tema.NEGRO), alignment=ft.Alignment.CENTER,
                            on_click=al_pulsar, tooltip=ayuda)

    atras = boton_redondo(ft.Icons.ARROW_BACK, lambda e: app.ir_a("inicio"), tema.BLANCO, "Volver")
    estrella = boton_redondo(ft.Icons.STAR_ROUNDED if favorito else ft.Icons.STAR_OUTLINE_ROUNDED,
                             alternar_favorito, tema.AMARILLO, "Favorito")
    barra = ft.Row([atras, pestanas(app), estrella], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    if app.pestana_ruta == "mapa":
        # el mapa ocupa toda la pantalla
        ancho = app.page.width or 390
        alto = app.page.height or 844
        return ft.Stack([
            mapa_ruta(ruta, ancho, alto),
            ft.Container(barra, left=12, right=12, top=12),
            ft.Container(leyenda(), bottom=16, left=0, right=0, alignment=ft.Alignment.CENTER),
        ], expand=True)

    contenido = [tarjeta_viaje(app, ruta), *avisos_ruta(app, ruta), linea_tiempo(ruta)]
    return ft.Container(ft.Column([barra, *contenido], spacing=14, scroll=ft.ScrollMode.AUTO,
                                  horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
                        padding=ft.Padding.only(left=16, top=12, right=16), expand=True)
