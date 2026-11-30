# esto es lo que devuelve a_estrella y lo que pinta la pantalla de ruta


class Parada:
    def __init__(self, estacion, linea, ascensor, minuto=0):
        self.estacion = estacion
        self.linea = linea              # la linea en la que vas en esta estacion
        self.ascensor = ascensor
        self.minuto = minuto            # minutos desde que sales
        self.transbordo_a = None        # si aqui cambias de linea, a cual
        self.minutos_transbordo = 0     # lo que tardas en cambiar (andar + esperar)


class Ruta:
    def __init__(self, paradas, minutos, preferencia="rapida"):
        self.paradas = paradas
        self.minutos = minutos
        self.preferencia = preferencia
        self.origen = paradas[0].estacion
        self.destino = paradas[-1].estacion
        self.num_paradas = len(paradas) - 1

    @property
    def transbordos(self):
        return [p for p in self.paradas if p.transbordo_a is not None]

    @property
    def lineas(self):
        # las lineas en el orden en que las coges
        lineas = [self.paradas[0].linea]
        for p in self.transbordos:
            lineas.append(p.transbordo_a)
        return lineas
