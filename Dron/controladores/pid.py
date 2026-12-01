
class PID:

    def __init__(
        self,
        kp,
        ki,
        kd,
        correccion_maxima=0.25,
        integral_maxima=0.15,
        derivada_filtro=0.2
    ):
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)

        self.correccion_maxima = abs(float(correccion_maxima))
        self.integral_maxima = abs(float(integral_maxima))
        self.derivada_filtro = max(0.0, min(1.0, derivada_filtro))

        self.integral = 0.0
        self.error_anterior = 0.0
        self.derivada = 0.0
        self.inicializado = False

    def actualizar(self, objetivo, actual, dt):

        if dt <= 0:
            return 0.0

        error = float(objetivo) - float(actual)

        # Proporcional
        proporcional = self.kp * error

        # Derivada filtrada
        if self.inicializado:
            derivada_actual = -(float(actual) - self.error_anterior) / dt

            self.derivada += self.derivada_filtro * (
                derivada_actual - self.derivada
            )
        else:
            self.derivada = 0.0
            self.inicializado = True

        self.error_anterior = float(actual)

        derivada = self.kd * self.derivada

        # Integral con anti-windup
        integral_anterior = self.integral

        self.integral += error * dt

        self.integral = max(
            -self.integral_maxima,
            min(self.integral_maxima, self.integral)
        )

        integral = self.ki * self.integral

        salida = proporcional + integral + derivada

        # Saturación de salida 
        limitada = max(
            -self.correccion_maxima,
            min(self.correccion_maxima, salida)
        )

        # Evitar acumulación integral contra la saturación
        if salida != limitada:
            self.integral = integral_anterior

        return limitada

    def reiniciar(self):
        self.integral = 0.0
        self.error_anterior = 0.0
        self.derivada = 0.0
        self.inicializado = False

    def configurar(self, kp=None, ki=None, kd=None):

        if kp is not None:
            self.kp = float(kp)

        if ki is not None:
            self.ki = float(ki)

        if kd is not None:
            self.kd = float(kd)
