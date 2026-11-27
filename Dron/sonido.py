import time
from machine import Pin, PWM
from .config import BUZZER_PIN


class Buzzer:
    def __init__(self):
        self.pwm = PWM(Pin(BUZZER_PIN))
        self.apagar()

    def tono(self, frecuencia, duracion):
        self.pwm.freq(frecuencia)
        self.pwm.duty_u16(32768)
        time.sleep(duracion)
        self.apagar()

    def apagar(self):
        self.pwm.duty_u16(0)

    def inicio(self):
        self.tono(1500, 0.5)
        self.tono(2000, 0.5)

    def calibracion(self):
        for _ in range(5):
            self.tono(2000, 0.2)
            time.sleep(0.2)
        self.tono(2500, 1)

    def apagado(self):
        self.tono(2000, 0.5)
        self.tono(1500, 0.5)

    def cerrar(self):
        self.apagar()
        self.pwm.deinit()

      