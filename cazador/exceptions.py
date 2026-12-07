"""
exceptions.py
Aquí dejo todas las excepciones personalizadas del juego, para que cuando algo
salga mal (letras en vez de números, longitud rara, clave mala...) el programa
NO se me cierre, sino que el controlador las atrape y muestre un mensaje.
"""


class ErrorCazadorContrasenas(Exception):
    """Esta es la excepción 'mamá': todas las demás heredan de ella.
    Así en el controlador puedo atrapar cualquier error del juego con un solo except."""

    def __init__(self, mensaje="Ocurrió un error en el juego"):
        super().__init__(mensaje)
        self.mensaje = mensaje


class EntradaNoNumericaError(ErrorCazadorContrasenas):
    """Se lanza cuando el usuario escribe algo que no es un entero (ej: 'hola' o '8.5')."""

    def __init__(self, entrada):
        self.entrada = entrada
        super().__init__(f"'{entrada}' no es un número entero válido, escribe solo dígitos.")


class LongitudInvalidaError(ErrorCazadorContrasenas):
    """Se lanza cuando la longitud es numérica pero está fuera del rango permitido."""

    def __init__(self, longitud, minimo, maximo):
        self.longitud = longitud
        self.minimo = minimo
        self.maximo = maximo
        super().__init__(
            f"La longitud {longitud} no sirve: debe estar entre {minimo} y {maximo} caracteres."
        )


class ContrasenaInvalidaError(ErrorCazadorContrasenas):
    """Se lanza cuando una contraseña no cumple alguna regla (falta mayúscula, hay repetidos, etc.).
    Guardo el 'motivo' para poder decirle al jugador exactamente qué falló."""

    def __init__(self, motivo, contrasena=""):
        self.motivo = motivo
        self.contrasena = contrasena
        super().__init__(f"Contraseña inválida: {motivo}")


class EstadoJuegoError(ErrorCazadorContrasenas):
    """Se lanza cuando se intenta hacer algo que el estado actual no permite
    (por ejemplo jugar una ronda después del game over)."""

    def __init__(self, mensaje="El juego no está en un estado que permita esa acción"):
        super().__init__(mensaje)


class Exceptions:
    """Clase de apoyo con métodos estáticos para validar entradas y describir errores.
    La hice para no andar repitiendo try/except por todos lados."""

    @staticmethod
    def convertir_a_entero(entrada):
        """Convierte lo que llegue a int o lanza EntradaNoNumericaError."""
        # Ojo: en Python True es un int, así que lo descarto a mano
        if isinstance(entrada, bool):
            raise EntradaNoNumericaError(entrada)
        if isinstance(entrada, int):
            return entrada
        try:
            return int(str(entrada).strip())
        except ValueError:
            raise EntradaNoNumericaError(entrada)

    @staticmethod
    def validar_longitud(longitud, minimo, maximo):
        """Revisa que la longitud esté dentro del rango; si no, lanza LongitudInvalidaError."""
        if longitud < minimo or longitud > maximo:
            raise LongitudInvalidaError(longitud, minimo, maximo)
        return longitud

    @staticmethod
    def describir(error):
        """Devuelve un texto bonito del error para mostrarlo en pantalla o consola."""
        if isinstance(error, ErrorCazadorContrasenas):
            return f"[{type(error).__name__}] {error.mensaje}"
        # Si es un error raro que no es mío, igual lo muestro sin que se caiga todo
        return f"[Error inesperado] {error}"
