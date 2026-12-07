"""Punto de entrada limpio para Cazador de Contraseñas."""
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent
# El backend existente usa imports absolutos internos (exceptions/models).
sys.path.insert(0, str(RAIZ / "cazador"))
sys.path.insert(0, str(RAIZ))

from controllers.juego_cazador import JuegoCazador
from views.vista_pygame import VistaPygame


def main():
    juego = JuegoCazador("Cazador")
    VistaPygame(juego, RAIZ).jugar()


if __name__ == "__main__":
    main()
