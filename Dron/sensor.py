import time
import math
from machine import Pin, I2C
from .config import I2C_ID, I2C_SDA, I2C_SCL, I2C_FREQ, MPU_ADDRESS


class MPU:
    def __init__(self):
        self.i2c = I2C(
            I2C_ID,
            sda=Pin(I2C_SDA),
            scl=Pin(I2C_SCL),
            freq=I2C_FREQ,
        )
        self.gx_offset = 0.0
        self.gy_offset = 0.0
        self.gz_offset = 0.0

    def iniciar(self):
        while True:
            try:
                self.i2c.writeto_mem(MPU_ADDRESS, 0x6B, b"\x00")
                self.i2c.writeto_mem(MPU_ADDRESS, 0x1A, b"\x03")
                self.i2c.writeto_mem(MPU_ADDRESS, 0x1B, b"\x00")
                self.i2c.writeto_mem(MPU_ADDRESS, 0x1C, b"\x00")
                self.i2c.writeto_mem(MPU_ADDRESS, 0x19, b"\x04")
                print("MPU inicializado")
                return
            except Exception as error:
                print("Error al iniciar MPU:", error)
                time.sleep(3)

    def calibrar(self, buzzer, muestras=500):
        print("Calibrando giroscopio...")
        buzzer.calibracion()

        suma_x = suma_y = suma_z = 0

        for _ in range(muestras):
            datos = self.i2c.readfrom_mem(MPU_ADDRESS, 0x43, 6)
            suma_x += int.from_bytes(datos[0:2], "big", True)
            suma_y += int.from_bytes(datos[2:4], "big", True)
            suma_z += int.from_bytes(datos[4:6], "big", True)
            time.sleep_ms(5)

        self.gx_offset = suma_x / muestras
        self.gy_offset = suma_y / muestras
        self.gz_offset = suma_z / muestras

        print("Calibracion terminada")

    def leer(self):
        datos = self.i2c.readfrom_mem(MPU_ADDRESS, 0x3B, 14)

        ax = int.from_bytes(datos[0:2], "big", True) / 16384
        ay = int.from_bytes(datos[2:4], "big", True) / 16384
        az = int.from_bytes(datos[4:6], "big", True) / 16384

        gx = (int.from_bytes(datos[8:10], "big", True) - self.gx_offset) / 131
        gy = (int.from_bytes(datos[10:12], "big", True) - self.gy_offset) / 131

        roll_acc = math.degrees(math.atan2(ay, az))
        pitch_acc = math.degrees(math.atan2(-ax, math.sqrt(ay * ay + az * az)))

        return roll_acc, pitch_acc, gx, gy
