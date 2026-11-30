from machine import Pin, PWM
import time

pines = (22,28,27,26)

motores:list[PWM] = []

for i in pines:
    motores.append(PWM(Pin(i)))
    
for i in motores:
    i.freq(1000)
    i.duty_ns(1_000_000)
    
time.sleep(1)
for i in motores:
    i.duty_ns(1_300_000)
    