import flet as ft

from src.ui.app import construir_app


def main(page):
    construir_app(page)

ft.run(main, assets_dir="assets")
