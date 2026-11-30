import json
from pathlib import Path

# lo guardamos fuera del proyecto porque si no "flet run -r" reinicia la app cada vez que se guarda algo
ARCHIVO = Path.home() / ".norteado" / "perfil.json"


class Perfil:
    def __init__(self, archivo=ARCHIVO):
        self.archivo = archivo
        datos = {}
        if archivo.exists():
            try:
                datos = json.loads(archivo.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass  # si el archivo esta roto empezamos de cero
        self.nombre = datos.get("nombre")
        self.favoritos = datos.get("favoritos", [])  # lista de {"origen": ..., "destino": ...}
        self.recientes = datos.get("recientes", [])  # las 5 ultimas rutas buscadas

    def guardar(self):
        datos = {"nombre": self.nombre, "favoritos": self.favoritos, "recientes": self.recientes}
        self.archivo.parent.mkdir(parents=True, exist_ok=True)
        self.archivo.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")

    def guardar_nombre(self, nombre):
        self.nombre = nombre.strip()
        self.guardar()

    def es_favorito(self, origen, destino):
        return {"origen": origen, "destino": destino} in self.favoritos

    def alternar_favorito(self, origen, destino):
        # si era favorito lo quita y si no lo pone el primero
        ruta = {"origen": origen, "destino": destino}
        if ruta in self.favoritos:
            self.favoritos.remove(ruta)
        else:
            self.favoritos.insert(0, ruta)
        self.guardar()
        return ruta in self.favoritos

    def anadir_reciente(self, origen, destino):
        ruta = {"origen": origen, "destino": destino}
        if ruta in self.recientes:
            self.recientes.remove(ruta)
        self.recientes = [ruta] + self.recientes[:4]
        self.guardar()
