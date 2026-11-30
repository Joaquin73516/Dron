
import asyncio
import ujson
import time
import network

from microdot import Microdot
from microdot.websocket import with_websocket


class Websocket:

    def __init__(self):
        self.app = Microdot()

        self.componentes = {
            "activo": False,
            "revision": time.ticks_ms()
        }

        self.timeout = 500

    async def conectar_wifi(self):

        wlan = network.WLAN(network.AP_IF)

        wlan.active(False)
        await asyncio.sleep_ms(500)

        wlan.config(
            essid="DRON_SIXSEVENALDO",
            password="BrrBrr67"
        )

        wlan.active(True)

        while not wlan.active():
            await asyncio.sleep_ms(100)

        print("Hotspot activo:", wlan.ifconfig()[0])

        return wlan

    def actualizar_componentes(self, datos):

        if not isinstance(datos, dict):
            return

        self.componentes.clear()
        self.componentes.update(datos)

        self.componentes["activo"] = True
        self.componentes["revision"] = time.ticks_ms()

    def desactivar_componentes(self):

        self.componentes["activo"] = False

        for nombre, valor in self.componentes.items():

            if nombre in ("activo", "revision"):
                continue

            if isinstance(valor, (int, float, bool)):
                self.componentes[nombre] = 0

    def route(self):

        @self.app.route("/ws")
        @with_websocket
        async def recibir_info(request, ws):

            print("[WS] Cliente conectado")

            try:
                while True:

                    mensaje = await ws.receive()

                    if mensaje is None:
                        break

                    if isinstance(mensaje, bytes):
                        mensaje = mensaje.decode()

                    datos = ujson.loads(mensaje)

                    self.actualizar_componentes(datos)

            except Exception as e:
                print("[WS] Error:", e)

            finally:
                self.desactivar_componentes()


    async def vigilar_conexion(self):

        while True:

            revision = self.componentes["revision"]

            diferencia = time.ticks_diff(
                time.ticks_ms(),
                revision
            )

            if self.componentes["activo"] and diferencia > self.timeout:
                self.desactivar_componentes()

            await asyncio.sleep_ms(20)

    async def loop_principal(self):

        while True:

            if self.componentes["activo"]:

                # Aquí se ejecutarán los componentes.

                pass

            await asyncio.sleep_ms(10)

    async def main(self):

        await self.conectar_wifi()

        self.route()

        await asyncio.gather(
            self.app.start_server(
                host="0.0.0.0",
                port=8765,
                debug=False
            ),
            self.vigilar_conexion(),
            self.loop_principal()
        )


web = Websocket()

try:
    asyncio.run(web.main())

except Exception as e:
    print("[MAIN] Error:", e)

finally:
    asyncio.new_event_loop()
