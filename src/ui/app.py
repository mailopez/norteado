import flet as ft

from src.logica.cargador_datos import cargar_estaciones, cargar_horarios
from src.logica.grafo import crear_red
from src.ui import tema
from src.ui.pantallas.bienvenida import vista_bienvenida
from src.ui.pantallas.inicio import vista_inicio
from src.ui.pantallas.juego import vista_juego
from src.ui.pantallas.ruta import vista_ruta
from src.usuario.perfil import Perfil

PANTALLAS = {
    "bienvenida": vista_bienvenida,
    "inicio": vista_inicio,
    "ruta": vista_ruta,
    "juego": vista_juego,
}


class App:
    # lo que comparten todas las pantallas
    def __init__(self, page):
        self.page = page
        self.perfil = Perfil()
        self.grafo = crear_red()
        self.estaciones = cargar_estaciones()
        self.horarios = cargar_horarios()

        # lo que va eligiendo el usuario en inicio
        self.origen = None
        self.destino = None
        self.preferencia = "rapida"   # o "accesible"
        self.fecha_hora = None        # None es salir ahora
        self.simular_lluvia = False   # para enseñar la lluvia en la presentacion

        # la ultima ruta calculada
        self.ruta = None
        self.llueve = False
        self.minutos_lluvia = 0
        self.pestana_ruta = "ruta"    # o "mapa"

        # aqui se va poniendo la pantalla que toca
        self.hueco = ft.Container(expand=True)

    def ir_a(self, nombre):
        self.hueco.content = PANTALLAS[nombre](self)
        self.page.update()

    def aviso(self, texto):
        self.page.show_dialog(ft.SnackBar(ft.Text(texto)))


def construir_app(page):
    page.title = "Norteado"
    page.theme = tema.crear_tema()
    page.fonts = tema.FUENTES
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = tema.CREMA
    page.padding = 0
    # tamaño de movil
    page.window.width = 400
    page.window.height = 844
    # para que el calendario y el reloj salgan en español
    espanol = ft.Locale("es", "ES")
    page.locale_configuration = ft.LocaleConfiguration(supported_locales=[espanol], current_locale=espanol)

    app = App(page)
    page.add(ft.SafeArea(app.hueco, expand=True))
    if app.perfil.nombre:
        app.ir_a("inicio")
    else:
        app.ir_a("bienvenida")
    return app
