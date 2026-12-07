"""
models/cazador.py
La entidad del jugador. Todos los atributos son "privados" (con _) y se acceden por @property
para que nadie desde afuera (ni el frontend) me deje la vida en 500 o los puntos en negativo.
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from exceptions import ErrorCazadorContrasenas


class Cazador:
    def __init__(self, nombre="Cazador", vida_maxima=100):
        self.nombre = nombre  # pasa por el setter
        self._vida_maxima = vida_maxima
        self._vida = vida_maxima
        self._puntos = 0
        self._encarcelado = False
        self._rondas_carcel = 0
        self._rondas_jugadas = 0
        self._cofres_malditos_seguidos = 0

    # ---------- Propiedades ----------
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        valor = str(valor).strip()
        if not valor:
            raise ErrorCazadorContrasenas("El nombre del cazador no puede estar vacío.")
        self._nombre = valor

    @property
    def vida(self):
        return self._vida

    @property
    def vida_maxima(self):
        return self._vida_maxima

    @property
    def puntos(self):
        return self._puntos

    @property
    def encarcelado(self):
        return self._encarcelado

    @property
    def rondas_carcel(self):
        return self._rondas_carcel

    @property
    def rondas_jugadas(self):
        return self._rondas_jugadas

    @property
    def cofres_malditos_seguidos(self):
        return self._cofres_malditos_seguidos

    # ---------- Métodos ----------
    def ajustar_puntos(self, delta):
        """Suma o resta puntos. Decidí que nunca bajen de 0 para que no haya puntaje negativo."""
        self._puntos = max(0, self._puntos + delta)
        return self._puntos

    def recibir_dano(self, dano):
        """Resta vida sin pasarse de 0. Devuelvo el daño real que recibió."""
        antes = self._vida
        self._vida = max(0, self._vida - max(0, dano))
        return antes - self._vida

    def curar(self, cantidad):
        """Suma vida sin pasarse de la máxima."""
        self._vida = min(self._vida_maxima, self._vida + max(0, cantidad))
        return self._vida

    def esta_vivo(self):
        return self._vida > 0

    def arrestar(self, rondas=2):
        """Lo mando a la cárcel por unas rondas."""
        self._encarcelado = True
        self._rondas_carcel = rondas

    def cumplir_ronda_de_carcel(self):
        """Descuenta una ronda de condena; si ya cumplió todo, lo libero. Devuelve las que faltan."""
        self._rondas_carcel = max(0, self._rondas_carcel - 1)
        if self._rondas_carcel == 0:
            self.liberar()
        return self._rondas_carcel

    def liberar(self):
        self._encarcelado = False
        self._rondas_carcel = 0
        self._cofres_malditos_seguidos = 0  # al salir empieza limpio

    def registrar_ronda(self):
        self._rondas_jugadas += 1

    def registrar_cofre_maldito(self):
        self._cofres_malditos_seguidos += 1

    def registrar_cofre_bueno(self):
        # Un cofre bueno corta la racha de malditos
        self._cofres_malditos_seguidos = 0

    def reiniciar_estado(self):
        """Lo dejo como recién creado (menos el nombre)."""
        self._vida = self._vida_maxima
        self._puntos = 0
        self._encarcelado = False
        self._rondas_carcel = 0
        self._rondas_jugadas = 0
        self._cofres_malditos_seguidos = 0


if __name__ == "__main__":
    c = Cazador("Prueba")
    c.ajustar_puntos(30)
    c.recibir_dano(40)
    c.curar(10)
    print(c.nombre, c.puntos, c.vida, c.esta_vivo())
