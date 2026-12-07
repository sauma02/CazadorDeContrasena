"""
models/contrasena.py
Aquí está la clase Contraseña: genera claves aleatorias y las valida.
"""
import os
import random
import string
import sys

# Este truco lo uso para poder correr el archivo directo y que encuentre exceptions.py en la raíz
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from exceptions import ContrasenaInvalidaError, Exceptions

# Caracteres especiales: uso dict.fromkeys para quitar duplicados (en la lista original
# hay un '*' repetido) y así ningún símbolo tiene más probabilidad que otro.
_ESPECIALES = "".join(dict.fromkeys("¿?=)(/**+-%&$#!"))
_TODOS = string.ascii_uppercase + string.ascii_lowercase + string.digits + _ESPECIALES


class Contraseña:
    """Genera y valida contraseñas sin caracteres repetidos."""

    MINIMO = 8
    # Como no se puede repetir ningún caracter, el máximo es la cantidad de caracteres únicos
    MAXIMO = len(set(_TODOS))
    MAYUSCULAS = string.ascii_uppercase
    MINUSCULAS = string.ascii_lowercase
    NUMEROS = string.digits
    ESPECIALES = _ESPECIALES

    def __init__(self, longitud):
        self._longitud = self.MINIMO
        self._valor = ""
        # Uso el setter para que valide la longitud desde el principio
        self.longitud = longitud

    # ---------- Propiedades (encapsulamiento) ----------
    @property
    def longitud(self):
        return self._longitud

    @longitud.setter
    def longitud(self, valor):
        # Primero convierto a entero (puede lanzar EntradaNoNumericaError)
        numero = Exceptions.convertir_a_entero(valor)
        # Luego reviso el rango (puede lanzar LongitudInvalidaError)
        self._longitud = Exceptions.validar_longitud(numero, self.MINIMO, self.MAXIMO)

    @property
    def valor(self):
        return self._valor

    # ---------- Creación ----------
    @classmethod
    def desde_texto(cls, texto):
        """Crea una Contraseña a partir de un texto que escribió el jugador, para poder
        validarla con los mismos métodos. Me salto el setter de longitud a propósito,
        porque si el texto es malo quiero que lo diga validar() y no el constructor."""
        objeto = cls(cls.MINIMO)
        objeto._valor = texto
        return objeto

    # ---------- Generación ----------
    def generar(self):
        """Genero la clave 100% al azar. Uso SystemRandom porque es más impredecible."""
        azar = random.SystemRandom()

        # Primero saco uno de cada tipo para garantizar las 4 condiciones obligatorias
        obligatorios = [
            azar.choice(self.MAYUSCULAS),
            azar.choice(self.MINUSCULAS),
            azar.choice(self.NUMEROS),
            azar.choice(self.ESPECIALES),
        ]

        # El resto sale del pool SIN los que ya escogí; con sample no se repite nada
        pool = [c for c in _TODOS if c not in obligatorios]
        restantes = azar.sample(pool, self._longitud - len(obligatorios))

        # Mezclo todo para que los obligatorios no queden siempre al inicio (sin orden predecible)
        caracteres = obligatorios + restantes
        azar.shuffle(caracteres)
        self._valor = "".join(caracteres)
        return self._valor

    # ---------- Validación ----------
    def validar(self, texto=None):
        """Validación estricta: si algo falla lanza ContrasenaInvalidaError con el motivo.
        Si no le paso texto, valida la contraseña que tiene guardada el objeto."""
        if texto is None:
            texto = self._valor

        if not isinstance(texto, str) or texto == "":
            raise ContrasenaInvalidaError("la contraseña está vacía o no es texto", str(texto))

        if len(texto) < self.MINIMO:
            raise ContrasenaInvalidaError(
                f"tiene {len(texto)} caracteres y el mínimo es {self.MINIMO}", texto
            )

        # Aquí valido que no se repitan caracteres para evitar errores
        repetidos = sorted({c for c in texto if texto.count(c) > 1})
        if repetidos:
            raise ContrasenaInvalidaError(
                f"tiene caracteres repetidos: {' '.join(repetidos)}", texto
            )

        if not any(c in self.MAYUSCULAS for c in texto):
            raise ContrasenaInvalidaError("le falta una letra mayúscula", texto)
        if not any(c in self.MINUSCULAS for c in texto):
            raise ContrasenaInvalidaError("le falta una letra minúscula", texto)
        if not any(c in self.NUMEROS for c in texto):
            raise ContrasenaInvalidaError("le falta un número", texto)
        if not any(c in self.ESPECIALES for c in texto):
            raise ContrasenaInvalidaError("le falta un carácter especial", texto)

        return True

    # ---------- Calidad ----------
    def calcular_puntaje(self, texto=None):
        """Calculo la calidad de la clave (0 a 100) para decidir qué cofre se abre.
        Primero la valido: si es inválida lanza el error y el controlador abre el maldito."""
        if texto is None:
            texto = self._valor
        self.validar(texto)

        puntaje = min(len(texto), 16) * 3                                # largo: hasta 48 puntos
        puntaje += 20                                                    # las 4 categorías (ya validadas)
        puntaje += min(sum(c in self.ESPECIALES for c in texto), 3) * 6  # especiales: hasta 18
        puntaje += min(sum(c in self.NUMEROS for c in texto), 3) * 4     # números: hasta 12
        return puntaje


if __name__ == "__main__":
    # Prueba rápida de la clase sola
    clave = Contraseña(12)
    print("Generada:", clave.generar())
    print("¿Válida?:", clave.validar())
    print("Calidad:", clave.calcular_puntaje())
    try:
        Contraseña.desde_texto("aaaaaaaa1!").validar()
    except ContrasenaInvalidaError as error:
        print(Exceptions.describir(error))
