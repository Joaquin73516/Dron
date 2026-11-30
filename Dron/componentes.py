import time


def crear_componentes():
    return {
        "activo": False,
        "arm": False,
        "throttle": 0.0,
        "roll": 0.0,
        "pitch": 0.0,
        "yaw": 0.0,
        "revision": time.ticks_ms()
    }


def actualizar(componentes, datos):
    if not isinstance(datos, dict):
        return False

    permitidos = ("arm", "throttle", "roll", "pitch", "yaw")

    try:
        nuevos = {}

        for nombre in permitidos:
            if nombre in datos:
                valor = datos[nombre]

                if nombre == "arm":
                    nuevos[nombre] = bool(valor)
                else:
                    valor = float(valor)

                    if nombre == "throttle":
                        nuevos[nombre] = max(0.0, min(1.0, valor))
                    else:
                        nuevos[nombre] = max(-1.0, min(1.0, valor))

        if not nuevos:
            return False

        componentes.update(nuevos)
        componentes["activo"] = True
        componentes["revision"] = time.ticks_ms()
        return True

    except Exception:
        return False


def clear(componentes):
    
    componentes["activo"] = False
    componentes["arm"] = False
    componentes["throttle"] = 0.0
    componentes["roll"] = 0.0
    componentes["pitch"] = 0.0
    componentes["yaw"] = 0.0
    componentes["revision"] = time.ticks_ms()
