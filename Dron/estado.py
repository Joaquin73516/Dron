import time


class Estado:
    def __init__(self):
        self.comando = {
            "throttle": 0.0,
            "roll": 0.0,
            "pitch": 0.0,
            "yaw": 0.0,
            "arm": False,
        }
        self.conectado = False
        self.cliente_activo = False
        self.armado = False
        self.ultimo_mensaje = time.ticks_ms()

    def actualizar(self, nuevo):
        if not isinstance(nuevo, dict):
            return

        for clave in ("throttle", "roll", "pitch", "yaw"):
            valor = nuevo.get(clave)

            if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                continue

            valor = float(valor)

            # Rechaza NaN e infinito sin depender de math.isfinite en teoria y segun un indu.
            if valor != valor or abs(valor) == float("inf"):
                continue

            minimo, maximo = (0.0, 1.0) if clave == "throttle" else (-1.0, 1.0)
            self.comando[clave] = max(minimo, min(maximo, valor))

        armado = nuevo.get("arm")
        if isinstance(armado, bool):
            self.comando["arm"] = armado

        self.ultimo_mensaje = time.ticks_ms()

    def detener_comandos(self):
        for clave in ("throttle", "roll", "pitch", "yaw"):
            self.comando[clave] = 0.0
        self.comando["arm"] = False
