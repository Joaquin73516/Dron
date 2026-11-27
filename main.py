
import uasyncio as asyncio
from Dron import *

async def main():

    estado = Estado()
    motores = Motores()
    sensor = Sensor()

    controlador = Controlador(
        estado,
        sensor,
        motores
    )

    servidor = ServidorWebSocket(estado)

    asyncio.create_task(controlador.ejecutar())

    await servidor.iniciar()


try:
    asyncio.run(main())

except KeyboardInterrupt:
    print("Sistema detenido")
