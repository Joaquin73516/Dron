import asyncio
import network
import time
from microdot import Microdot
import ujson
from microdot.websocket import with_websocket
from Dron import *

SSID = "DRON_SIXSEVENALDO"
PASSWORD = "BrrBrr67"
PUERTO = 8765
TIMEOUT_MS = 1500


class Servidor:
    def __init__(self):
        self.app = Microdot()
        self.componentes = {}
        self.motores = Motores()
        self.loop = LoopPrincipal(self.componentes, self.motores)

    async def hotspot(self):
        wlan = network.WLAN(network.AP_IF)
        wlan.active(False)
        await asyncio.sleep_ms(200)

        wlan.config(essid=SSID, password=PASSWORD)
        wlan.active(True)

        while not wlan.active():
            await asyncio.sleep_ms(100)

        print("IP:", wlan.ifconfig()[0])
        return wlan

    def rutas(self):
        
        @self.app.route("/ws")
        @with_websocket
        async def recibir_info(request, ws):
            print("Conectado")
            try:
                while True:

                    mensaje = await ws.receive()

                    if mensaje is None:
                        break

                    if isinstance(mensaje, bytes):
                        mensaje = mensaje.decode()

                    datos = ujson.loads(mensaje)

                    actualizar(datos, self.componentes)

            except Exception as e:
                print("[WS] Error:", e)

    async def comunicacion(self):
        while True:
        
                
            if self.componentes.get("revision"):
                
                diferencia = time.ticks_diff(
                    time.ticks_ms(),
                    self.componentes["revision"]
                )
                
                if diferencia > TIMEOUT_MS:
                    self.componentes.clear()
                
            await asyncio.sleep_ms(20)

    async def main(self):
        await self.hotspot()
        self.rutas()

        asyncio.create_task(self.loop.ejecutar())
        asyncio.create_task(self.comunicacion())

        await self.app.start_server(
            host="0.0.0.0",
            port=PUERTO,
            debug=False
        )


async def iniciar():
    servidor = Servidor()
    await servidor.main()


try:
    feed.encendido()
    asyncio.run(iniciar())
except KeyboardInterrupt:
    feed.encendido()
    pass

except Exception as error:
    print("Error:", error)
finally:
    asyncio.new_event_loop()
