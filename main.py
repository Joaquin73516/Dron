import asyncio
import network
import time
from microdot import Microdot
from microdot.websocket import with_websocket
from Dron import *

SSID = "DRON_SIXSEVENALDO"
PASSWORD = "BrrBrr67"
PUERTO = 8765
TIMEOUT_MS = 500


class Servidor:
    def __init__(self):
        self.app = Microdot()
        self.componentes = crear_componentes()
        self.motores = Motores()
        self.loop = LoopPrincipal(self.componentes, self.motores)
        self.ultimo_mensaje = time.ticks_ms()

    async def hotspot(self):
        wlan = network.WLAN(network.AP_IF)
        wlan.active(False)
        await asyncio.sleep_ms(200)

        wlan.config(essid=SSID, password=PASSWORD)
        wlan.active(True)

        while not wlan.active():
            await asyncio.sleep_ms(100)

        print("[WIFI] Hotspot:", wlan.ifconfig()[0])
        return wlan

    def rutas(self):
        @self.app.route("/ws")
        @with_websocket
        async def recibir_comandos(request, ws):
            print("Conectado")
            try:
                while True:
                    mensaje = await ws.receive()

                    if mensaje is None:
                        break

                    if isinstance(mensaje, bytes):
                        mensaje = mensaje.decode()

                    try:
                        import ujson
                        datos = ujson.loads(mensaje)
                    except Exception:
                        continue

                    if actualizar(self.componentes, datos):
                        self.ultimo_mensaje = time.ticks_ms()

            except Exception as error:
                print("Error:", error)

            finally:
                clear(self.componentes)
                print("Desconectado")

    async def comunicacion(self):
        while True:
            diferencia = time.ticks_diff(
                time.ticks_ms(),
                self.ultimo_mensaje
            )

            if diferencia > TIMEOUT_MS:
                clear(self.componentes)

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
except Exception as error:
    print("Error:", error)
finally:
    asyncio.new_event_loop()
