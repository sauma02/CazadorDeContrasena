"""
controllers/juego_cazador.py
Controlador principal (la "C" del MVC). Aquí coordino Contraseña, Cofre y Cazador y
armo el ResultadoRonda que el frontend (Pygame) usa para saber qué mostrar, animar y sonar.
Este archivo NO tiene prints en la lógica: los prints solo están en el modo consola de abajo.
"""
import os
import random
import sys
from dataclasses import asdict, dataclass

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from exceptions import (
    ErrorCazadorContrasenas,
    EntradaNoNumericaError,
    EstadoJuegoError,
    Exceptions,
    LongitudInvalidaError,
)
from models.cazador import Cazador
from models.cofre import Cofre
from models.contrasena import Contraseña


@dataclass
class ResultadoRonda:
    """El 'contrato' con el frontend: todo lo que pasó en una ronda en un solo objeto."""
    exito: bool
    password_generada: str
    tipo_cofre: str          # "Común", "Raro", "Legendario", "Maldito" (o "Ninguno" si no hubo cofre)
    puntos_delta: int
    puntos_totales: int
    dano_recibido: int
    vida_actual: int
    evento_especial: str = "ninguno"  # ninguno | screamer_abelardo | bomba_patria | arresto_carcel | game_over
    mensaje_pantalla: str = ""
    mensaje_error: str = ""
    # Extras que me parecieron útiles para el HUD del frontend
    calidad: int = 0
    rondas_jugadas: int = 0
    encarcelado: bool = False
    rondas_carcel_restantes: int = 0

    def a_diccionario(self):
        return asdict(self)


@dataclass(frozen=True)
class Mision:
    """Objetivo que el jugador debe cumplir con su propia contraseña."""
    numero: int
    titulo: str
    descripcion: str
    longitud_minima: int
    especiales_minimos: int
    numeros_minimos: int

    def a_diccionario(self):
        return asdict(self)


class JuegoCazador:
    # Reglas del juego (constantes para ajustar el balance fácil)
    MALDITOS_PARA_ARRESTO = 3
    RONDAS_CARCEL = 2
    PROB_BOMBA = 0.20      # chance de bomba al fallar o en ronda de castigo
    DANO_BOMBA = 10
    PROB_CAPTURA = 0.08    # chance de que la policía lo atrape al fallar
    MISIONES = (
        Mision(1, "Ritual de entrada", "Mínimo 8 caracteres, 1 número y 1 símbolo.", 8, 1, 1),
        Mision(2, "Cámara blindada", "Mínimo 12 caracteres, 2 números y 2 símbolos.", 12, 2, 2),
        Mision(3, "Trono del abismo", "Mínimo 16 caracteres, 3 números y 3 símbolos.", 16, 3, 3),
    )

    def __init__(self, nombre="Cazador", vida=100, semilla=None, castigar_errores_entrada=True):
        self._cazador = Cazador(nombre, vida)
        # Random aparte para los eventos; con 'semilla' puedo repetir pruebas
        self._azar = random.Random(semilla)
        # Si es True, escribir mal la longitud cuenta como ronda fallida (cofre maldito)
        self._castigar_errores_entrada = castigar_errores_entrada
        self._indice_mision = 0

    # ---------- Propiedades de solo lectura para el frontend ----------
    @property
    def cazador(self):
        return self._cazador

    @property
    def juego_terminado(self):
        return not self._cazador.esta_vivo()

    def obtener_estado(self):
        """Foto del estado actual, útil para dibujar el HUD sin jugar una ronda."""
        c = self._cazador
        return {
            "nombre": c.nombre, "vida": c.vida, "vida_maxima": c.vida_maxima,
            "puntos": c.puntos, "encarcelado": c.encarcelado,
            "rondas_carcel": c.rondas_carcel, "rondas_jugadas": c.rondas_jugadas,
            "cofres_malditos_seguidos": c.cofres_malditos_seguidos,
            "juego_terminado": self.juego_terminado,
        }

    def obtener_mision(self):
        """Devuelve la misión actual para que la vista la muestre sin duplicar reglas."""
        return self.MISIONES[self._indice_mision].a_diccionario()

    def generar_contrasena_aleatoria(self, longitud=None):
        """Genera una clave impredecible con SystemRandom para el modo aleatorio."""
        if longitud is None:
            longitud = self.MISIONES[self._indice_mision].longitud_minima
        clave = Contraseña(longitud)
        return clave.generar()

    def reiniciar_juego(self):
        self._cazador.reiniciar_estado()
        self._indice_mision = 0

    # ---------- Método principal ----------
    def jugar_ronda(self, longitud, password_usuario=None):
        """Juega una ronda y SIEMPRE devuelve un ResultadoRonda (nunca deja pasar una excepción
        del juego). 'longitud' puede ser int o texto crudo del input; 'password_usuario' es
        opcional por si el jugador quiere escribir su propia clave en vez de generarla."""
        try:
            if self.juego_terminado:
                raise EstadoJuegoError("Ya no tienes vida. Reinicia el juego para volver a jugar.")
            if self._cazador.encarcelado:
                return self._ronda_en_carcel()
            return self._ronda_normal(longitud, password_usuario)
        except EstadoJuegoError as error:
            # Aquí no hay cofre ni castigo, solo aviso del error
            return self._armar_resultado(False, "", "Ninguno", 0, 0, 0, "ninguno",
                                         "", Exceptions.describir(error))

    # ---------- Ronda normal ----------
    def _ronda_normal(self, longitud, password_usuario):
        mision = self.MISIONES[self._indice_mision]
        texto = password_usuario if password_usuario is not None else ""
        calidad = 0
        mensaje_error = ""
        try:
            if password_usuario is not None:
                clave = Contraseña.desde_texto(password_usuario)
            else:
                clave = Contraseña(longitud)   # puede lanzar errores de longitud/entrada
                texto = clave.generar()
            clave.validar()
            motivo_mision = self._motivo_mision(texto, mision)
            if motivo_mision:
                raise ErrorCazadorContrasenas(motivo_mision)
            calidad = clave.calcular_puntaje()
            valida = True
        except (EntradaNoNumericaError, LongitudInvalidaError) as error:
            # Error de captura del usuario: según la configuración lo castigo o solo aviso
            if not self._castigar_errores_entrada:
                return self._armar_resultado(False, "", "Ninguno", 0, 0, 0, "ninguno",
                                             "Revisa lo que escribiste.", Exceptions.describir(error))
            valida = False
            mensaje_error = Exceptions.describir(error)
        except ErrorCazadorContrasenas as error:
            # ContrasenaInvalidaError y cualquier otro error del juego
            valida = False
            mensaje_error = Exceptions.describir(error)

        self._cazador.registrar_ronda()

        # La calidad decide el cofre (el jugador no escoge)
        cofre = Cofre.desde_calidad(calidad, valida)
        puntos_antes = self._cazador.puntos
        vida_antes = self._cazador.vida
        cofre.abrir(self._cazador)  # polimorfismo: cada cofre hace lo suyo

        evento = "ninguno"
        mensaje = cofre.mensaje()

        if valida:
            self._cazador.registrar_cofre_bueno()
            mensaje += f" Misión {mision.numero} superada: prepara la siguiente."
            self._indice_mision = (self._indice_mision + 1) % len(self.MISIONES)
        else:
            self._cazador.registrar_cofre_maldito()
            evento = "screamer_abelardo"
            if self._cazador.cofres_malditos_seguidos >= self.MALDITOS_PARA_ARRESTO:
                self._cazador.arrestar(self.RONDAS_CARCEL)
                evento = "arresto_carcel"
                mensaje += f" ¡Tres malditos seguidos! Te arrestaron por {self.RONDAS_CARCEL} rondas."
            elif self._azar.random() < self.PROB_CAPTURA:
                self._cazador.arrestar(self.RONDAS_CARCEL)
                evento = "arresto_carcel"
                mensaje += f" ¡Te capturó la policía! Quedas {self.RONDAS_CARCEL} rondas en la cárcel."
            elif self._azar.random() < self.PROB_BOMBA:
                self._cazador.recibir_dano(self.DANO_BOMBA)
                evento = "bomba_patria"
                mensaje += f" ¡Y cayó la bomba de la patria! -{self.DANO_BOMBA} de vida."

        # Game over tiene prioridad sobre cualquier otro evento
        if not self._cazador.esta_vivo():
            evento = "game_over"
            mensaje += " Te quedaste sin vida. GAME OVER."

        return self._armar_resultado(valida, texto, cofre.nombre,
                                     self._cazador.puntos - puntos_antes,
                                     vida_antes - self._cazador.vida,
                                     calidad, evento, mensaje, mensaje_error)

    @staticmethod
    def _motivo_mision(texto, mision):
        """Explica el primer requisito de la misión que todavía no se cumple."""
        if len(texto) < mision.longitud_minima:
            return f"La misión exige al menos {mision.longitud_minima} caracteres."
        numeros = sum(c.isdigit() for c in texto)
        if numeros < mision.numeros_minimos:
            return f"La misión exige al menos {mision.numeros_minimos} números."
        especiales = sum(c in Contraseña.ESPECIALES for c in texto)
        if especiales < mision.especiales_minimos:
            return f"La misión exige al menos {mision.especiales_minimos} símbolos especiales."
        return ""

    # ---------- Ronda de castigo (en la cárcel) ----------
    def _ronda_en_carcel(self):
        self._cazador.registrar_ronda()
        vida_antes = self._cazador.vida
        evento = "arresto_carcel"
        faltan = self._cazador.cumplir_ronda_de_carcel()
        mensaje = "Sigues tras las rejas, no puedes abrir cofres esta ronda."
        if faltan == 0:
            mensaje = "Cumpliste tu condena en esta ronda. Después de esto quedas libre."

        # En ronda de castigo también puede caer una bomba
        if self._azar.random() < self.PROB_BOMBA:
            self._cazador.recibir_dano(self.DANO_BOMBA)
            evento = "bomba_patria"
            mensaje += f" ¡Cayó la bomba de la patria en la cárcel! -{self.DANO_BOMBA} de vida."

        if not self._cazador.esta_vivo():
            evento = "game_over"
            mensaje += " Te quedaste sin vida. GAME OVER."

        resultado = self._armar_resultado(False, "", "Ninguno", 0, vida_antes - self._cazador.vida,
                                          0, evento, mensaje, "")
        # Si ya fue liberado, 'encarcelado' sale False; por eso lo dejo reflejado tal cual
        return resultado

    # ---------- Auxiliar ----------
    def _armar_resultado(self, exito, password, tipo_cofre, puntos_delta, dano, calidad,
                         evento, mensaje, mensaje_error):
        c = self._cazador
        return ResultadoRonda(
            exito=exito, password_generada=password, tipo_cofre=tipo_cofre,
            puntos_delta=puntos_delta, puntos_totales=c.puntos,
            dano_recibido=dano, vida_actual=c.vida,
            evento_especial=evento, mensaje_pantalla=mensaje, mensaje_error=mensaje_error,
            calidad=calidad, rondas_jugadas=c.rondas_jugadas,
            encarcelado=c.encarcelado, rondas_carcel_restantes=c.rondas_carcel,
        )


# ======================= MODO PRUEBA EN CONSOLA =======================
def pruebas_automaticas():
    """Pruebo la lógica con asserts para estar seguro de que todo funciona sin interfaz."""
    print("=== Pruebas automáticas ===")
    from exceptions import ContrasenaInvalidaError

    # 1. Todas las longitudes posibles generan claves válidas y sin repetidos
    for largo in range(Contraseña.MINIMO, Contraseña.MAXIMO + 1):
        c = Contraseña(largo)
        t = c.generar()
        assert len(t) == largo and len(set(t)) == largo and c.validar()
    print(f"OK: claves válidas y sin repetidos de {Contraseña.MINIMO} a {Contraseña.MAXIMO} caracteres")

    # 2. Excepciones de entrada
    for malo, error in [("hola", EntradaNoNumericaError), ("7", LongitudInvalidaError),
                        (500, LongitudInvalidaError), ("8.5", EntradaNoNumericaError)]:
        try:
            Contraseña(malo)
            raise AssertionError("debió fallar")
        except error:
            pass
    print("OK: excepciones de entrada")

    # 3. Validación estricta
    for clave in ["abc", "aaaaaaaa1!", "ABCDEFGH1!", "abcdefgh1!", "Abcdefgh!x", "Abcdefgh12"]:
        try:
            Contraseña.desde_texto(clave).validar()
            raise AssertionError(f"{clave} debió ser inválida")
        except ContrasenaInvalidaError:
            pass
    print("OK: validación estricta")

    # 4. Cofres por calidad
    esperado = {50: "Común", 65: "Raro", 90: "Legendario"}
    for calidad, nombre in esperado.items():
        assert Cofre.desde_calidad(calidad).nombre == nombre
    assert Cofre.desde_calidad(99, valida=False).nombre == "Maldito"
    print("OK: fábrica de cofres")

    # 5. Ronda buena
    juego = JuegoCazador("Test", semilla=1)
    r = juego.jugar_ronda(14)
    assert r.exito and r.puntos_delta > 0 and r.tipo_cofre != "Maldito"
    print("OK: ronda válida ->", r.tipo_cofre, r.puntos_delta)

    # 6. Racha de malditos -> cárcel -> libertad
    juego = JuegoCazador("Test", semilla=2)
    eventos = []
    for _ in range(3):
        eventos.append(juego.jugar_ronda("hola").evento_especial)
        if juego.cazador.encarcelado:
            break
    assert juego.cazador.encarcelado and "arresto_carcel" in eventos
    while juego.cazador.encarcelado and not juego.juego_terminado:
        juego.jugar_ronda(10)
    print("OK: arresto y liberación")

    # 7. Game over y bloqueo posterior
    juego = JuegoCazador("Test", semilla=3)
    for _ in range(200):
        r = juego.jugar_ronda("x")
        if juego.juego_terminado:
            break
    assert juego.juego_terminado and r.evento_especial == "game_over"
    r2 = juego.jugar_ronda(10)
    assert not r2.exito and r2.mensaje_error
    juego.reiniciar_juego()
    assert not juego.juego_terminado and juego.cazador.puntos == 0
    print("OK: game over y reinicio")
    print("=== Todo bien ===\n")


def _mostrar(r):
    print(f"\n  Clave: {r.password_generada or '(ninguna)'}")
    print(f"  Cofre: {r.tipo_cofre} | Puntos: {r.puntos_delta:+d} (total {r.puntos_totales}) "
          f"| Vida: {r.vida_actual} (daño {r.dano_recibido})")
    print(f"  Evento: {r.evento_especial}")
    print(f"  {r.mensaje_pantalla}")
    if r.mensaje_error:
        print(f"  Error: {r.mensaje_error}")


def modo_consola():
    juego = JuegoCazador("Cazador")
    print("=== CAZADOR DE CONTRASEÑAS ===")
    print(f"Escribe la longitud ({Contraseña.MINIMO}-{Contraseña.MAXIMO}) o 'salir'.")
    while True:
        entrada = input("\nLongitud > ").strip()
        if entrada.lower() in ("salir", "s"):
            break
        _mostrar(juego.jugar_ronda(entrada))
        if juego.juego_terminado:
            if input("¿Reiniciar? (s/n) > ").strip().lower() == "s":
                juego.reiniciar_juego()
            else:
                break
    print(f"\nFin. Puntaje final: {juego.cazador.puntos}")


if __name__ == "__main__":
    pruebas_automaticas()
    modo_consola()
