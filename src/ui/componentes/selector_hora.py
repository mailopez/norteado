from datetime import datetime, timedelta

import flet as ft

from src.ui import tema

DIAS_CORTOS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


def selector_hora(app):
    momento = app.fecha_hora or datetime.now()

    def guardar(nuevo):
        app.fecha_hora = nuevo
        app.ir_a("inicio")

    def al_elegir_fecha(e):
        # flet da la fecha en hora utc y en españa salia el dia de antes,
        # por eso la pasamos a nuestra hora
        d = e.control.value.astimezone()
        guardar(momento.replace(year=d.year, month=d.month, day=d.day))

    def al_elegir_hora(e):
        h = e.control.value
        guardar(momento.replace(hour=h.hour, minute=h.minute))

    calendario = ft.DatePicker(value=momento, on_change=al_elegir_fecha,
                               first_date=datetime.now() - timedelta(days=1),
                               last_date=datetime.now() + timedelta(days=90),
                               help_text="¿Qué día viajas?")
    reloj = ft.TimePicker(value=momento.time(), on_change=al_elegir_hora,
                          help_text="¿A qué hora sales?")

    es_ahora = app.fecha_hora is None
    es_hoy = momento.date() == datetime.now().date()
    texto_dia = "Hoy" if es_hoy else f"{DIAS_CORTOS[momento.weekday()]} {momento:%d/%m}"
    return ft.Row([
        tema.pastilla("Salir ahora", es_ahora, lambda e: guardar(None), ft.Icons.SCHEDULE),
        tema.pastilla(texto_dia, not es_hoy, lambda e: app.page.show_dialog(calendario),
                      ft.Icons.CALENDAR_TODAY),
        tema.pastilla(f"{momento:%H:%M}", not es_ahora, lambda e: app.page.show_dialog(reloj),
                      ft.Icons.EDIT_OUTLINED),
    ], spacing=6)
