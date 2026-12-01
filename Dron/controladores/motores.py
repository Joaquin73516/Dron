
from machine import Pin, PWM


class Motores:

    PINES = (28, 22, 27, 26)

    FRECUENCIA = 50

    MINIMO_ARMADO = 1_000_000
    MINIMO_VUELO = 1_500_000
    MAXIMO = 2_000_000

    def __init__(self):
        self.pwm = []

        for pin in self.PINES:
            motor = PWM(Pin(pin))
            motor.freq(self.FRECUENCIA)
            self.pwm.append(motor)

        self.detener()

    def _escribir(self, indice, valor):
        valor = max(0.0, min(1.0, float(valor)))

        pulso = self.MINIMO_VUELO + valor * (
            self.MAXIMO - self.MINIMO_VUELO
        )

        self.pwm[indice].duty_ns(int(pulso))

    def controlar(self, throttle, roll, pitch, yaw):
        throttle = max(0.0, min(1.0, float(throttle)))
        roll = max(-1.0, min(1.0, float(roll)))
        pitch = max(-1.0, min(1.0, float(pitch)))
        yaw = max(-1.0, min(1.0, float(yaw)))

        mezclas = (
            throttle + pitch + roll - yaw,
            throttle + pitch - roll + yaw,
            throttle - pitch - roll - yaw,
            throttle - pitch + roll + yaw
        )

        for indice, valor in enumerate(mezclas):
            self._escribir(indice, valor)

    def detener(self):
        for motor in self.pwm:
            motor.duty_ns(self.MINIMO_ARMADO)

    def desinicializar(self):
        self.detener()

        for motor in self.pwm:
            motor.deinit()
