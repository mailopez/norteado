def horario_del_dia(fecha, horarios):
    # devuelve (apertura, cierre, nombre del festivo o None)
    # en nochebuena, navidad, nochevieja y año nuevo metrorrey cambia el horario
    especial = horarios["dias_especiales"].get(fecha.strftime("%m-%d"), {})
    apertura = especial.get("apertura", horarios["apertura"])
    cierre = especial.get("cierre", horarios["cierre"])
    return apertura, cierre, especial.get("nombre")


def abierto(fecha, horarios):
    apertura, cierre, _ = horario_del_dia(fecha, horarios)
    return apertura <= fecha.strftime("%H:%M") < cierre


#creamos funcion que nos dice el tiempo de espera en minutos para una línea, día y hora
def tiempoEspera(fechaExac, linea, horarios):
    # de media esperas la mitad de lo que tarda en pasar el tren
    # si a esa hora no hay metro devolvemos None
    if not abierto(fechaExac, horarios):
        return None
    return horarios["frecuencia_min"][str(linea)] / 2


def estado_servicio(fecha, horarios):
    # esto es lo que sale en la tarjeta de servicio de inicio
    apertura, cierre, festivo = horario_del_dia(fecha, horarios)
    cierre_texto = "00:00" if cierre == "24:00" else cierre
    if not abierto(fecha, horarios):
        if fecha.strftime("%H:%M") >= cierre:
            detalle = f"{festivo} cierra a las {cierre_texto}" if festivo else "Abre a las " + horarios["apertura"]
        else:
            detalle = f"{festivo}: abre a las {apertura}" if festivo else "Abre a las " + apertura
        return {"abierto": False, "texto": "Cerrado", "detalle": detalle}

    frecuencias = horarios["frecuencia_min"].values()
    texto = f"Cada {min(frecuencias):.0f}-{max(frecuencias):.0f} min"
    detalle = (festivo + ", " if festivo else "Abierto, ") + "hasta las " + cierre_texto
    return {"abierto": True, "texto": texto, "detalle": detalle}
