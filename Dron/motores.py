from machine import Pin, PWM
from .config import MOTOR_PINS, ESC_MINIMO_NS


class Motores:
    def __init__(self):
        self.escs = []

    def iniciar(self):
        if self.escs:
            return

        for pin in MOTOR_PINS:
            esc = PWM(Pin(pin))
            esc.freq(50)
            esc.duty_ns(ESC_MINIMO_NS)
            self.escs.append(esc)

        print("ESC inicializados")

    def aplicar(self, valores):
        if len(valores) != 4 or len(self.escs) != 4:
            self.apagar()
            return

        for esc, valor in zip(self.escs, valores):
            esc.duty_ns(int(valor * 1_000_000))

    def apagar(self):
        for esc in self.escs:
            esc.duty_ns(ESC_MINIMO_NS)

    def cerrar(self):
        self.apagar()
        for esc in self.escs:
            esc.deinit()
        self.escs.clear()
        print("PWM deshabilitados")
