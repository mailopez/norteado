from datetime import timedelta

from anytree import Node, find

from src.logica.heuristica import heuristica
from src.logica.horarios import tiempoEspera
from src.logica.modelos import Parada, Ruta


def rutaMasCorta(redMetro, horarios, estacion1, estacion2, fechaExac, preferencia,
                 traza=None, llueve=False):
    def h(estacion):
        return heuristica(redMetro, estacion, estacion2)

    # la raiz es la estacion de salida, todavia sin linea
    # g = coste para el A* y t = minutos reales del viaje
    raiz = Node(estacion1, linea=None, g=0, t=0, f=h(estacion1), cerrado=True)
    return rutaMasCortaAux(redMetro, horarios, raiz, estacion2, fechaExac, preferencia, raiz, h, traza, llueve)


def rutaMasCortaAux(redMetro, horarios, estacionact, estacionfin, fechaExac, preferencia, raiz, h, traza, llueve):
    g0 = estacionact.g
    t0 = estacionact.t
    for vecino in redMetro.neighbors(estacionact.name):
        linea_vecino = redMetro[estacionact.name][vecino]["linea"]
        tramo = redMetro[estacionact.name][vecino]["weight"]
        if llueve:
            # con lluvia los trenes van como mucho a 50 km/h y el tramo tarda mas
            tramo += redMetro[estacionact.name][vecino]["lluvia"]
        # la espera depende de la hora a la que llegas a la estacion, no de la de salida
        momento = fechaExac + timedelta(minutes=t0)
        espera_inicial = 0

        if estacionact.linea is None:
            # salimos de la raiz asi que hay que esperar al primer tren
            espera = tiempoEspera(momento, linea_vecino, horarios)
            if espera is None:
                continue
            espera_inicial = espera
            g1 = g0 + espera + tramo
            t1 = t0 + espera + tramo
            estbase = estacionact
        elif linea_vecino != estacionact.linea:
            # trasbordo: andar hasta el otro anden + esperar el tren de la otra linea
            if preferencia == "accesible" and not redMetro.nodes[estacionact.name]["ascensor"]:
                continue
            espera = tiempoEspera(momento, linea_vecino, horarios)
            if espera is None:
                continue
            extra = redMetro.nodes[estacionact.name]["trasbordo"] + espera
            g1 = g0 + extra + tramo
            t1 = t0 + extra + tramo
            # metemos un nodo "trasbordo" en el arbol para saber luego donde se cambia
            estbase = find(raiz, lambda n: n.parent is estacionact and n.name == "trasbordo"
                           and n.linea == linea_vecino)
            if estbase is None:
                estbase = Node("trasbordo", linea=linea_vecino, parent=estacionact, minutos=extra,
                               g=g0 + extra, t=t0 + extra, f=0, cerrado=True)
        else:
            # misma linea, solo se suma el tramo
            g1 = g0 + tramo
            t1 = t0 + tramo
            estbase = estacionact

        # miramos si ya teniamos esa estacion en esa linea
        # (la raiz vale para cualquier linea porque volver a la salida nunca compensa)
        e = find(raiz, lambda n: n.name == vecino and (n.linea == linea_vecino or n is raiz))
        if e is not None:
            if e.cerrado or g1 >= e.g:
                continue
            # el camino nuevo es mejor, quitamos el viejo del arbol
            e.parent = None
        Node(vecino, linea=linea_vecino, parent=estbase, g=g1, t=t1, f=g1 + h(vecino),
             cerrado=False, espera_inicial=espera_inicial)

    # las hojas abiertas son la lista de abiertos
    hojas_abiertas = [n for n in raiz.leaves if not n.cerrado]
    if not hojas_abiertas:
        return None
    actual = min(hojas_abiertas, key=lambda n: n.f)
    actual.cerrado = True

    if traza is not None:
        # esto solo lo usa herramientas/traza_astar.py para sacar las tablas de la memoria
        abiertos = [(n, n.g, n.f - n.g) for n in hojas_abiertas if n is not actual]
        abiertos.sort(key=lambda x: x[1] + x[2])
        cerrados = [n for n in raiz.descendants if n.cerrado and n.name != "trasbordo" and n is not actual]
        traza.append({"actual": (actual, actual.g, actual.f - actual.g),
                      "abiertos": abiertos, "cerrados": cerrados})

    if actual.name == estacionfin:
        return actual
    return rutaMasCortaAux(redMetro, horarios, actual, estacionfin, fechaExac, preferencia, raiz, h, traza, llueve)


def construir_ruta(redMetro, final, preferencia):
    # recorremos el camino del arbol desde la raiz hasta el destino y lo pasamos a Ruta
    camino = final.path
    paradas = []
    for i, nodo in enumerate(camino):
        if nodo.name == "trasbordo":
            # el trasbordo se apunta en la parada de antes, que es donde cambias
            paradas[-1].transbordo_a = nodo.linea
            paradas[-1].minutos_transbordo = round(nodo.minutos, 1)
            continue
        if nodo.linea is None:
            # la raiz no tiene linea, cogemos la del siguiente y su minuto es la espera del primer tren
            linea = camino[i + 1].linea
            minuto = camino[i + 1].espera_inicial
        else:
            linea = nodo.linea
            minuto = nodo.t
        paradas.append(Parada(nodo.name, linea, redMetro.nodes[nodo.name]["ascensor"], round(minuto, 1)))
    return Ruta(paradas, round(final.t), preferencia)


def a_estrella(redMetro, horarios, origen, destino, preferencia, fecha_hora, traza=None, llueve=False):
    # esta es la que llama la app, devuelve la Ruta o None si no hay (por ejemplo metro cerrado)
    final = rutaMasCorta(redMetro, horarios, origen, destino, fecha_hora, preferencia, traza, llueve)
    if final is None:
        return None
    return construir_ruta(redMetro, final, preferencia)
