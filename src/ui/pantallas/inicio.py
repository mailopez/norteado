from datetime import datetime

import flet as ft

from src.ui import tema
from src.ui.componentes.mascota import mascota
from src.ui.componentes.selector_estaciones import selector_estaciones
from src.ui.componentes.selector_hora import selector_hora
from src.logica.a_estrella import a_estrella
from src.logica.horarios import estado_servicio
from src.logica.clima import tiempo_ahora, tiempo_en

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
PREFERENCIAS = [("rapida", "Más rápida", ft.Icons.BOLT),
                ("accesible", "Accesible", ft.Icons.ACCESSIBLE)]


def tarjeta_portada():
    texto = ft.Column([
        ft.Text("MONTERREY", size=26, weight=ft.FontWeight.W_900, color=tema.NEGRO),
        ft.Container(ft.Text("se mueve", size=24, font_family=tema.LETRA_CURSIVA, italic=True,
                             color=tema.CORAL), padding=ft.Padding.only(left=30)),
        ft.Text("CONTIGO.", size=26, weight=ft.FontWeight.W_900, color=tema.NEGRO),
    ], spacing=-8)
    return tema.tarjeta(ft.Stack([
        ft.Container(width=100, height=100, border_radius=50, bgcolor=tema.CORAL, left=-35, bottom=-45),
        ft.Container(texto, left=18, top=16),
        ft.Container(mascota("saludo", alto=170), right=14, bottom=-8),
        ft.Container(ft.Text("¿Listo para tu viaje?", font_family=tema.LETRA_CURSIVA, italic=True, size=12),
                     bgcolor=tema.BLANCO, border_radius=12,
                     padding=ft.Padding.symmetric(vertical=6, horizontal=10),
                     left=14, bottom=14, rotate=ft.Rotate(-0.06)),
    ]), fondo=tema.ROSA, padding=0, alto=170)


def vista_inicio(app):
    momento = app.fecha_hora or datetime.now()
    servicio = estado_servicio(momento, app.horarios)
    es_ahora = app.fecha_hora is None

    # el tiempo en monterrey a la hora que sales
    clima = tiempo_ahora() if es_ahora else tiempo_en(momento)
    llueve = app.simular_lluvia or (clima is not None and clima["llueve"])

    def elegir_preferencia(clave):
        app.preferencia = clave
        app.ir_a("inicio")

    preferencias = ft.Row([tema.pastilla(texto, clave == app.preferencia,
                                         lambda e, c=clave: elegir_preferencia(c), icono)
                           for clave, texto, icono in PREFERENCIAS], spacing=6)

    def elegir_origen(nombre):
        app.origen = nombre

    def elegir_destino(nombre):
        app.destino = nombre

    lineas = {nombre: datos["lineas"] for nombre, datos in app.estaciones.items()}
    desde = selector_estaciones("Desde", tema.AMARILLO, lineas, elegir_origen)
    hasta = selector_estaciones("Hasta", tema.ROSA, lineas, elegir_destino)
    desde.data.value, hasta.data.value = app.origen, app.destino

    def intercambiar(e):
        app.origen, app.destino = app.destino, app.origen
        desde.data.value, hasta.data.value = app.origen, app.destino
        app.page.update()

    boton_intercambiar = ft.Container(
        ft.Icon(ft.Icons.SWAP_VERT, color=tema.NEGRO, size=20), width=36, height=36,
        border_radius=18, bgcolor=tema.AMARILLO, alignment=ft.Alignment.CENTER,
        on_click=intercambiar, tooltip="Intercambiar",
    )

    def trazar(e=None):
        if not app.origen or not app.destino:
            app.aviso("Elige desde dónde sales y a dónde vas")
            return
        if app.origen == app.destino:
            app.aviso("El origen y el destino son la misma estación")
            return
        if not servicio["abierto"]:
            app.aviso(f"El metro está cerrado a esa hora. {servicio['detalle']}")
            return
        ruta = a_estrella(app.grafo, app.horarios, app.origen, app.destino, app.preferencia, momento,
                          llueve=llueve)
        if ruta is None:
            if app.preferencia == "accesible":
                app.aviso("No hay ruta sin escaleras: habría que cambiar de línea en una estación sin ascensor")
            else:
                app.aviso("No hay ninguna ruta posible a esa hora")
            return
        app.ruta = ruta
        app.llueve = llueve
        if llueve:
            # la calculamos tambien sin lluvia para ver cuanto mas tarda
            seco = a_estrella(app.grafo, app.horarios, app.origen, app.destino, app.preferencia, momento)
            app.minutos_lluvia = ruta.minutos - seco.minutos
        app.perfil.anadir_reciente(app.origen, app.destino)
        app.pestana_ruta = "ruta"
        app.ir_a("ruta")

    separador = ft.Divider(height=1, color=tema.CREMA_OSCURO)
    arma_tu_ruta = tema.tarjeta(ft.Column([
        ft.Row([ft.Text("Arma tu ruta", size=17, weight=ft.FontWeight.W_600, expand=True),
                ft.Icon(ft.Icons.ROUTE, color=tema.NEGRO, size=20)]),
        preferencias,
        selector_hora(app),
        separador,
        ft.Stack([
            ft.Column([desde, separador, hasta], spacing=4),
            ft.Container(boton_intercambiar, right=0, top=18),
        ]),
        tema.boton_negro("Trazar ruta", trazar),
    ], spacing=10), padding=16)

    # si tocas el tiempo se simula que llueve
    def cambiar_lluvia(e):
        app.simular_lluvia = not app.simular_lluvia
        app.ir_a("inicio")

    if llueve:
        icono_clima, color_clima = ft.Icons.WATER_DROP, tema.AZUL
    elif clima is None:
        icono_clima, color_clima = ft.Icons.CLOUD_OFF, tema.GRIS
    else:
        icono_clima, color_clima = ft.Icons.WB_SUNNY_OUTLINED, tema.NEGRO
    texto_clima = "" if clima is None else f"{clima['temperatura']}°"
    boton_clima = ft.Container(
        ft.Row([ft.Icon(icono_clima, size=14, color=color_clima),
                ft.Text(texto_clima, size=11, weight=ft.FontWeight.W_700)], spacing=2, tight=True),
        on_click=cambiar_lluvia,
        tooltip="Quitar la lluvia simulada" if app.simular_lluvia else "Simular lluvia")

    detalle = servicio["detalle"]
    if servicio["abierto"] and app.simular_lluvia:
        detalle = "Lluvia simulada"
    elif servicio["abierto"] and llueve:
        detalle = "Llueve · va más despacio"
    tarjeta_servicio = tema.tarjeta(ft.Column([
        ft.Row([tema.antetitulo("Servicio" if es_ahora else f"Servicio {momento:%H:%M}"),
                boton_clima], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Row([ft.Container(width=8, height=8, border_radius=4,
                             bgcolor="#2E9E5B" if servicio["abierto"] else tema.CORAL),
                ft.Text(servicio["texto"], size=15, weight=ft.FontWeight.W_800)], spacing=6),
        ft.Text(detalle, size=10, color=tema.NEGRO),
    ], spacing=3), fondo=tema.AMARILLO, padding=14)

    def lanzar(ruta_guardada):
        app.origen, app.destino = ruta_guardada["origen"], ruta_guardada["destino"]
        trazar()

    # salen 2: primero favoritos y luego recientes
    tus_rutas = [(r, ft.Icons.STAR_ROUNDED) for r in app.perfil.favoritos]
    tus_rutas += [(r, ft.Icons.HISTORY) for r in app.perfil.recientes if r not in app.perfil.favoritos]
    filas = [
        ft.Container(ft.Row([ft.Icon(icono, size=13, color=tema.AMARILLO),
                             ft.Text(f"{r['origen']} → {r['destino']}", size=11, color=ft.Colors.WHITE,
                                     weight=ft.FontWeight.W_600, no_wrap=True,
                                     overflow=ft.TextOverflow.ELLIPSIS, expand=True)], spacing=4),
                     on_click=lambda e, r=r: lanzar(r))
        for r, icono in tus_rutas[:2]
    ] or [ft.Text("Aquí saldrán tus rutas", size=11, color=ft.Colors.WHITE)]
    tarjeta_rutas = tema.tarjeta(ft.Column([tema.antetitulo("Tus rutas", ft.Colors.WHITE)] + filas,
                                           spacing=5), fondo=tema.AZUL, padding=14)

    boton_juego = ft.Container(ft.Icon(ft.Icons.SPORTS_ESPORTS_OUTLINED, color=tema.NEGRO, size=22),
                               width=44, height=44, border_radius=22, bgcolor=tema.BLANCO,
                               border=ft.Border.all(1.2, tema.NEGRO), alignment=ft.Alignment.CENTER,
                               on_click=lambda e: app.ir_a("juego"), tooltip="Metro taquero")

    # lo juntamos todo
    ahora = datetime.now()
    return ft.Container(ft.Column([
        tema.cabecera(f"{DIAS[ahora.weekday()]} · {ahora:%H:%M}", "Hola, ", app.perfil.nombre or "",
                      derecha=ft.Row([boton_juego, tema.logo(al_pulsar=lambda e: app.ir_a("bienvenida"))],
                                     spacing=8)),
        tarjeta_portada(),
        arma_tu_ruta,
        ft.Row([ft.Container(tarjeta_servicio, expand=True), ft.Container(tarjeta_rutas, expand=True)],
               vertical_alignment=ft.CrossAxisAlignment.STRETCH, height=92),
    ], spacing=12, scroll=ft.ScrollMode.AUTO),
        padding=ft.Padding.only(left=16, top=12, right=16), expand=True)
