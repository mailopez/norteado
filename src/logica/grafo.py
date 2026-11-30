import networkx as nx

from src.logica.cargador_datos import leer
from src.logica.lluvia import minutos_extra_lluvia


def crear_red():
    # creamos un grafo que representa la red de metro
    redMetro = nx.Graph()

    # cada estacion es un nodo y guardamos sus datos dentro
    # trasbordo = -1 significa que ahi no se puede cambiar de linea
    for e in leer("estaciones.json")["estaciones"]:
        redMetro.add_node(e["nombre"], latitud=e["lat"], longitud=e["lon"],
                          ascensor=e["ascensor"], trasbordo=-1)

    # en las 3 estaciones de trasbordo ponemos los minutos que se tarda andando
    for t in leer("transbordos.json")["transbordos"]:
        redMetro.nodes[t["estacion"]]["trasbordo"] = t["minutos_andando"]

    # agregamos aristas con peso el tiempo de viaje y la linea
    # lluvia = minutos de mas que tarda el tramo si llueve
    datos_lluvia = leer("lluvia.json")
    for c in leer("conexiones.json")["conexiones"]:
        redMetro.add_edge(c["desde"], c["hasta"], weight=c["minutos"], linea=c["linea"],
                          lluvia=minutos_extra_lluvia(c["metros"], datos_lluvia))

    return redMetro
