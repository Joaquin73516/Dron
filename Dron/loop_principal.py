import asyncio
from .controladores import feed


class LoopPrincipal:
    def __init__(self, componentes, motores):
        self.componentes = componentes
        self.motores = motores

    async def ejecutar(self):
        while True:
            c = self.componentes

            if c["activo"] and c["arm"]:
                self.motores.controlar(
                    throttle=c["throttle"],
                    roll=c["roll"],
                    pitch=c["pitch"],
                    yaw=c["yaw"]
                )
                feed.conect()
            else:
                feed.Blink()
                self.motores.detener()

            await asyncio.sleep_ms(10)
