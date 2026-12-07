"""
models/cofre.py
Jerarquía de cofres: una clase base y cuatro hijas. El jugador NO escoge el cofre,
lo decide la calidad de la contraseña (polimorfismo: todos se abren igual pero cada uno hace lo suyo).
"""
import os
import sys
from abc import ABC, abstractmethod

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Umbrales de calidad (los dejé aquí arriba por si luego quiero cambiarlos fácil)
UMBRAL_RARO = 60
UMBRAL_LEGENDARIO = 80
DANO_MALDITO = 15


class Cofre(ABC):
    """Clase base. Es abstracta porque un cofre 'genérico' no existe en el juego."""

    def __init__(self, nombre, puntos, dano=0):
        self._nombre = nombre
        self._puntos = puntos
        self._dano = dano

    @property
    def nombre(self):
        return self._nombre

    @property
    def puntos(self):
        return self._puntos

    @property
    def dano(self):
        return self._dano

    @abstractmethod
    def mensaje(self):
        """Cada cofre tiene su propio texto para mostrar en pantalla."""

    def abrir(self, cazador):
        """Aplica el efecto del cofre al cazador. Las hijas pueden sobrescribirlo."""
        cazador.ajustar_puntos(self._puntos)

    # Fábrica: según la calidad de la clave devuelvo el cofre que toca
    @classmethod
    def desde_calidad(cls, calidad, valida=True):
        """Si la contraseña no fue válida siempre sale el maldito; si fue válida,
        mientras más calidad tenga, mejor el cofre."""
        if not valida:
            return CofreMaldito()
        if calidad >= UMBRAL_LEGENDARIO:
            return CofreLegendario()
        if calidad >= UMBRAL_RARO:
            return CofreRaro()
        return CofreComun()


class CofreComun(Cofre):
    def __init__(self):
        super().__init__("Común", 10)

    def mensaje(self):
        return "Abriste un cofre Común: +10 puntos."


class CofreRaro(Cofre):
    def __init__(self):
        super().__init__("Raro", 25)

    def mensaje(self):
        return "¡Cofre Raro! Buena clave, +25 puntos."


class CofreLegendario(Cofre):
    def __init__(self):
        super().__init__("Legendario", 50)

    def mensaje(self):
        return "¡¡COFRE LEGENDARIO!! Clave de nivel experto, +50 puntos."


class CofreMaldito(Cofre):
    def __init__(self):
        # Resta 20 puntos y además le hace daño a la vida
        super().__init__("Maldito", -20, DANO_MALDITO)

    def mensaje(self):
        return f"Cofre Maldito... pierdes 20 puntos y {self._dano} de vida."

    def abrir(self, cazador):
        # Primero hago lo normal del padre (restar puntos) y luego sumo el daño propio de este cofre
        super().abrir(cazador)
        cazador.recibir_dano(self._dano)


if __name__ == "__main__":
    for calidad, valida in [(50, True), (65, True), (90, True), (0, False)]:
        cofre = Cofre.desde_calidad(calidad, valida)
        print(f"Calidad {calidad} -> {cofre.nombre}: {cofre.mensaje()}")
