
import asyncio
from .controladores import feed


class LoopPrincipal:

    def __init__(self, componentes, motores, controladores=None):
        self.componentes = componentes
        self.motores = motores
        self.controladores = controladores

        self.armado_anterior = False

    async def ejecutar(self):

        while True:
            await asyncio.sleep_ms(10)

            c = self.componentes

            activo = all(
                c.get(k) is not None
                for k in (
                    "arm",
                    "revision",
                    "throttle",
                    "roll",
                    "pitch",
                    "yaw"
                )
            )

            armado = activo and c["arm"] and c["revision"]

            if armado:

                self.motores.controlar(
                    throttle=c["throttle"],
                    roll=c["roll"],
                    pitch=c["pitch"],
                    yaw=c["yaw"]
                )

            else:
                self.motores.detener()

            if self.armado_anterior and not armado:
                if self.controladores:
                    for pid in self.controladores:
                        pid.reiniciar()

            self.armado_anterior = armado

            if activo:
                feed.conect()
            else:
                feed.Blink()
