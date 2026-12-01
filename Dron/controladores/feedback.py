from machine import Pin, PWM
import time

class Feedback():
    def __init__(self) -> None:
        
        self.buzzer = PWM(Pin(1))
        self.buzzer.freq(2500)
        self.led = Pin(6,Pin.OUT)
        
    def _on(self):
        self.buzzer.duty_u16(65535)
        self.led.value(1)
    
    def _off(self):
        self.buzzer.duty_u16(0)
        self.led.value(0)
        
    def encendido(self, val = 1.0):
        self._on()
        time.sleep(val)
        self._off()
        
    def Blink(self):
        for i in range(3):
            self.encendido(0.1)
            time.sleep(0.1)
    
    def conect(self):
        self.led.value(1)
        