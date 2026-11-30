

class PID:
    def __init__(self, kp, ki, kd, limite=1.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.limite = abs(limite)
        self.integral = 0.0
        self.error_anterior = 0.0

    def calcular(self, objetivo, actual, dt):
        if dt <= 0:
            return 0.0

        error = objetivo - actual
        self.integral += error * dt

        derivada = (error - self.error_anterior) / dt
        self.error_anterior = error

        salida = (
            self.kp * error
            + self.ki * self.integral
            + self.kd * derivada
        )

        return max(-self.limite, min(self.limite, salida))

    def reiniciar(self):
        self.integral = 0.0
        self.error_anterior = 0.0
