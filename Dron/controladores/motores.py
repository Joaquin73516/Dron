from machine import Pin, PWM
class Motores:
  
    PINES = (28, 22, 27, 26)

    FRECUENCIA = 50
    MINIMO_US = 1000
    MAXIMO_US = 2000

    def __init__(self):
        self.pwm = []

        for pin in self.PINES:
            motor = PWM(Pin(pin))
            motor.freq(self.FRECUENCIA)
            self.pwm.append(motor)

        self.detener()

    def _escribir(self, indice, valor):
        valor = max(0.0, min(1.0, valor))
        pulso = self.MINIMO_US + valor * (
            self.MAXIMO_US - self.MINIMO_US
        )
        self.pwm[indice].duty_ns(int(pulso * 1000))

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
            motor.duty_ns(self.MINIMO_US * 1000)

    def desinicializar(self):
        self.detener()
        for motor in self.pwm:
            motor.deinit()
