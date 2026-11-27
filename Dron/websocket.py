
import network
import ujson
import time

from microdot import Microdot
from microdot.websocket import with_websocket

from .config import SSID, PASSWORD


class ServidorWebSocket:

    def __init__(self, estado):
        self.estado = estado
        self.ap = network.WLAN(network.AP_IF)
        self.app = Microdot()

        self._registrar_rutas()

    def _registrar_rutas(self):

        @self.app.route("/")
        async def inicio(request):
            return {
                "servicio": "DRON",
                "estado": "activo",
                "websocket": "/ws"
            }

        @self.app.route("/ws")
        @with_websocket
        async def receptor(request, ws):

            if self.estado.cliente_activo:
                await ws.close()
                return

            self.estado.cliente_activo = True
            self.estado.conectado = True
            self.estado.ultimo_mensaje = time.ticks_ms()

            print("Conectado")

            try:
                while True:
                    mensaje = await ws.receive()

                    if mensaje is None:
                        break

                    if isinstance(mensaje, bytes):
                        mensaje = mensaje.decode()

                    try:
                        datos = ujson.loads(mensaje)
                    except (ValueError, TypeError):
                        continue

                    self.estado.ultimo_mensaje = time.ticks_ms()
                    self.estado.actualizar(datos)

            except Exception as error:
                print("Conexion cerrada:", error)

            finally:
                self.estado.conectado = False
                self.estado.cliente_activo = False

                self.estado.detener_comandos()

                print("Desconectado")

    def iniciar_wifi(self):

        self.ap.active(True)

        self.ap.config(
            essid=SSID,
            password=PASSWORD,
            authmode=network.AUTH_WPA2_PSK
        )

        while not self.ap.active():
            pass

        print("Punto de acceso activo")
    

    async def iniciar(self,port=80):

        self.iniciar_wifi()

        print(f"ws://192.168.4.1:{port}/ws")

        await self.app.start_server(
            host="0.0.0.0",
            port=port,
            debug=False
        )
