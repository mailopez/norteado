import flet as ft

POSES = {
    "saludo": "mascota/saludo.png",
    "caminando": "mascota/caminando.png",
    "guino": "mascota/guino.png",
}


def mascota(pose="saludo", alto=200):
    return ft.Image(src=POSES.get(pose, POSES["saludo"]), height=alto, fit=ft.BoxFit.CONTAIN)
