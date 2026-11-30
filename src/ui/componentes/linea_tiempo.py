import flet as ft

from src.ui import tema


def texto_ascensor(parada):
    if parada.ascensor:
        return ft.Row([ft.Icon(ft.Icons.ELEVATOR_OUTLINED, size=12, color="#2E9E5B"),
                       ft.Text("Con ascensor", size=10, color="#2E9E5B")], spacing=2, tight=True)
    return ft.Row([ft.Icon(ft.Icons.STAIRS_OUTLINED, size=12, color=tema.CORAL),
                   ft.Text("Solo escaleras", size=10, color=tema.CORAL)], spacing=2, tight=True)


def fila(parada, tipo, color_barra, numero):
    # tipo: salida, transbordo, llegada o paso
    importante = tipo != "paso"
    if tipo == "llegada":
        punto = ft.Container(ft.Icon(ft.Icons.PLACE_OUTLINED, color=ft.Colors.WHITE, size=16),
                             width=30, height=30, border_radius=15, bgcolor=tema.CORAL,
                             alignment=ft.Alignment.CENTER)
    elif importante:
        color = tema.COLOR_LINEA[parada.transbordo_a or parada.linea]
        punto = ft.Container(ft.Text(str(numero), size=12, weight=ft.FontWeight.W_700),
                             width=30, height=30, border_radius=15, bgcolor=color,
                             alignment=ft.Alignment.CENTER)
    else:
        punto = ft.Container(width=12, height=12, border_radius=6, bgcolor=tema.BLANCO,
                             border=ft.Border.all(3, tema.COLOR_LINEA[parada.linea]))

    alto_barra = 46 if importante else 24
    columna = ft.Column([
        ft.Container(punto, height=30 if importante else 14, alignment=ft.Alignment.CENTER),
        ft.Container(width=4, height=alto_barra, bgcolor=color_barra),
    ], spacing=0, width=30, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    minuto = f"min {parada.minuto:g}"
    if tipo == "salida":
        antes, detalle = "Salida", f"Sube a la Línea {parada.linea}"
    elif tipo == "llegada":
        antes, detalle = f"Llegada · {minuto}", ""
    elif tipo == "transbordo":
        antes = f"Transbordo · {minuto}"
        detalle = f"Cambia a la Línea {parada.transbordo_a} · +{parada.minutos_transbordo:g} min"
    else:
        antes, detalle = "", ""

    textos = [ft.Text(parada.estacion, size=16 if importante else 13,
                      weight=ft.FontWeight.W_800 if importante else ft.FontWeight.W_500,
                      color=tema.NEGRO if importante else tema.GRIS)]
    if antes:
        textos.insert(0, tema.antetitulo(antes, tema.GRIS))
    pie = [texto_ascensor(parada)] if importante else []
    if detalle:
        pie.insert(0, ft.Text(detalle, size=11, color=tema.GRIS))
    if pie:
        textos.append(ft.Row(pie, spacing=8, wrap=True))
    return ft.Row([columna, ft.Column(textos, spacing=1, expand=True)],
                  vertical_alignment=ft.CrossAxisAlignment.START, spacing=12)


def linea_tiempo(ruta):
    filas, numero = [], 0
    ultima = len(ruta.paradas) - 1
    for i, p in enumerate(ruta.paradas):
        if i == 0:
            tipo = "salida"
        elif i == ultima:
            tipo = "llegada"
        elif p.transbordo_a:
            tipo = "transbordo"
        else:
            tipo = "paso"
        if tipo != "paso":
            numero += 1
        siguiente_linea = p.transbordo_a or (ruta.paradas[i + 1].linea if i < ultima else None)
        color = tema.COLOR_LINEA[siguiente_linea] if siguiente_linea else None
        filas.append(fila(p, tipo, color, numero))
    return tema.tarjeta(ft.Column(filas, spacing=0), padding=20)
