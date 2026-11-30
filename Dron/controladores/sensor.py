from machine import I2C, Pin


class MPU9250:
    DIRECCION = 0x68
    REGISTRO_ID = 0x75
    REGISTRO_INICIO = 0x3B

    def __init__(self, sda=14, scl=15, bus=1, frecuencia=100000):
        self.i2c = I2C(
            bus,
            sda=Pin(sda),
            scl=Pin(scl),
            freq=frecuencia
        )

        if self.DIRECCION not in self.i2c.scan():
            raise OSError("No se detectó el MPU9250 en 0x68")

        self.i2c.writeto_mem(self.DIRECCION, 0x6B, b"\x00")
        self.i2c.writeto_mem(self.DIRECCION, 0x1C, b"\x00")
        self.i2c.writeto_mem(self.DIRECCION, 0x1B, b"\x00")

    @staticmethod
    def _signed(high, low):
        valor = (high << 8) | low
        return valor - 65536 if valor & 0x8000 else valor

    def leer_raw(self):
        datos = self.i2c.readfrom_mem(
            self.DIRECCION,
            self.REGISTRO_INICIO,
            14
        )

        ax = self._signed(datos[0], datos[1])
        ay = self._signed(datos[2], datos[3])
        az = self._signed(datos[4], datos[5])

        gx = self._signed(datos[8], datos[9])
        gy = self._signed(datos[10], datos[11])
        gz = self._signed(datos[12], datos[13])

        return {
            "accel": (ax, ay, az),
            "gyro": (gx, gy, gz)
        }

    def leer(self):
        datos = self.leer_raw()

        return {
            "accel_g": tuple(v / 16384 for v in datos["accel"]),
            "gyro_dps": tuple(v / 131 for v in datos["gyro"])
        }
