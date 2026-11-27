from .config import MAX_CORRECCION

class PID:
    def __init__(self, kp, ki, kd):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0.0

    def calcular(self, angulo, objetivo, velocidad, dt):
        error = angulo - objetivo
        self.integral = max(-100, min(100, self.integral + error * dt))

        salida = (
            self.kp * error
            + self.ki * self.integral
            + self.kd * velocidad
        )

        return max(-MAX_CORRECCION, min(MAX_CORRECCION, salida))

    def reset(self):
        self.integral = 0.0

class FiltroComplementario: #esto es de un repo que explicaba el filtro complementario de control por pid
    def __init__(self, alpha):
        self.alpha = alpha
        self.roll = 0.0
        self.pitch = 0.0

    def iniciar(self, roll, pitch):
        self.roll = roll
        self.pitch = pitch

    def actualizar(self, roll_acc, pitch_acc, gx, gy, dt):
        self.roll = self.alpha * (self.roll + gx * dt) + (1 - self.alpha) * roll_acc
        self.pitch = self.alpha * (self.pitch + gy * dt) + (1 - self.alpha) * pitch_acc
        return self.roll, self.pitch
