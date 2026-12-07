"""Lanzador único de Cazador de Contraseñas.

Ejecuta este archivo desde cualquier ubicación. En el primer arranque instala
pygame-ce si no está disponible, genera los assets faltantes y abre el juego.
"""
from pathlib import Path
import importlib
import subprocess
import sys

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "cazador"))
sys.path.insert(0, str(RAIZ))


def instalar_si_falta(modulo, paquete):
    """Instala únicamente la dependencia necesaria para iniciar el juego."""
    try:
        importlib.import_module(modulo)
    except ImportError:
        print(f"Instalando {paquete} por primera vez...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", paquete])


def preparar_dependencias():
    instalar_si_falta("pygame", "pygame-ce")


def preparar_assets():
    marcador = RAIZ / "assets" / "scenes" / "mazmorra.png"
    if not marcador.exists():
        instalar_si_falta("PIL", "Pillow")
        # El generador crea los archivos al importarse y no necesita red.
        import tools.generar_assets  # noqa: F401


def main():
    preparar_dependencias()
    preparar_assets()
    from controllers.juego_cazador import JuegoCazador
    from views.vista_pygame import VistaPygame
    VistaPygame(JuegoCazador("Cazador"), RAIZ).jugar()


if __name__ == "__main__":
    main()
