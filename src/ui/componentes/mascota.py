import flet as ft

POSES = {
    "saludo": "mascota/saludo.png",
    "caminando": "mascota/caminando.png",
}


def mascota(pose, alto):
    return ft.Image(src=POSES[pose], height=alto, fit=ft.BoxFit.CONTAIN)
