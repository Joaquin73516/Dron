import time
import uasyncio as asyncio

from .config import *
from .pid import PID, FiltroComplementario


class Controlador:
    def __init__(self, estado, sensor, motores):
        self.estado = estado
        self.sensor = sensor
        self.motores = motores

        self.pid_roll = PID(KP_ROLL, KI_ROLL, KD_ROLL)
        self.pid_pitch = PID(KP_PITCH, KI_PITCH, KD_PITCH)
        self.filtro = FiltroComplementario(ALPHA)

        self.armado = False
        self.inicio_armado = 0
        self.ultimo = time.ticks_ms()

    def reset(self):
        self.pid_roll.reset()
        self.pid_pitch.reset()

    def desarmar(self):
        if self.armado:
            print("Motores desarmados")

        self.armado = False
        self.estado.armado = False
        self.motores.apagar()
        self.reset()

    async def ejecutar(self):
        while True:
            ahora = time.ticks_ms()

            tiempo_comunicacion = time.ticks_diff(
                ahora, self.estado.ultimo_mensaje
            )
            seguro = (
                self.estado.conectado
                and tiempo_comunicacion < TIMEOUT_COMUNICACION_MS
            )

            if not seguro:
                self.estado.comando["arm"] = False

            if not self.estado.comando["arm"]:
                self.desarmar()
                await asyncio.sleep_ms(5)
                continue

            if not self.armado:
                try:
                    roll, pitch, _, _ = self.sensor.leer()
                except Exception as error:
                    print("Error del MPU:", error)
                    self.estado.comando["arm"] = False
                    self.desarmar()
                    await asyncio.sleep_ms(5)
                    continue

                self.armado = True
                self.estado.armado = True
                self.inicio_armado = ahora
                self.ultimo = ahora
                self.filtro.iniciar(roll, pitch)
                self.reset()
                self.motores.apagar()
                print("Armando motores...")

            if time.ticks_diff(ahora, self.inicio_armado) < TIEMPO_ARMADO_MS:
                self.motores.apagar()
                await asyncio.sleep_ms(5)
                continue

            dt = time.ticks_diff(ahora, self.ultimo) / 1000
            self.ultimo = ahora

            if dt <= 0 or dt > MAX_DT:
                self.motores.apagar()
                await asyncio.sleep_ms(5)
                continue

            try:
                roll_acc, pitch_acc, gx, gy = self.sensor.leer()
            except Exception as error:
                print("Error del MPU:", error)
                self.estado.comando["arm"] = False
                self.desarmar()
                await asyncio.sleep_ms(5)
                continue

            comando = self.estado.comando
            objetivo_roll = comando["roll"] * MAX_ANGULO
            objetivo_pitch = comando["pitch"] * MAX_ANGULO

            roll, pitch = self.filtro.actualizar(
                roll_acc, pitch_acc, gx, gy, dt
            )

            correccion_roll = self.pid_roll.calcular(
                roll, objetivo_roll, gx, dt
            )
            correccion_pitch = self.pid_pitch.calcular(
                pitch, objetivo_pitch, gy, dt
            )

            base = BASE_MIN + comando["throttle"] * (BASE_MAX - BASE_MIN)

            motores = (
                base - correccion_pitch - correccion_roll,
                base + correccion_pitch + correccion_roll,
                base - correccion_pitch + correccion_roll,
                base + correccion_pitch - correccion_roll,
            )

            motores = tuple(
                max(MOTOR_MIN, min(MOTOR_MAX, valor))
                for valor in motores
            )

            self.motores.aplicar(motores)

            print(
                "R:", round(roll, 2),
                "P:", round(pitch, 2),
                "|",
                *(round(valor, 3) for valor in motores)
            )

            await asyncio.sleep_ms(5)
