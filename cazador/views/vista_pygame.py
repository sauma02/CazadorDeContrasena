"""Vista Pygame del Cazador de Contraseñas.

La vista solo presenta datos y llama al controlador; no duplica reglas del juego.
"""
from pathlib import Path
import random
import time
import pygame


class VistaPygame:
    ANCHO, ALTO = 1100, 700
    FPS = 60
    BG = (12, 10, 18)
    PANEL = (24, 21, 32)
    BORDE = (89, 69, 102)
    TEXTO = (231, 221, 196)
    DORADO = (211, 164, 65)
    ROJO = (178, 42, 55)
    VERDE = (82, 167, 112)

    def __init__(self, juego, raiz=None):
        pygame.init()
        pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        self.juego = juego
        self.raiz = Path(raiz or Path(__file__).resolve().parents[2])
        self.pantalla = pygame.display.set_mode((self.ANCHO, self.ALTO))
        pygame.display.set_caption("Cazador de Contraseñas · Dungeon Dark Goth")
        self.reloj = pygame.time.Clock()
        self.fuentes = {
            "titulo": pygame.font.SysFont("serif", 32, bold=True),
            "subtitulo": pygame.font.SysFont("serif", 20, bold=True),
            "normal": pygame.font.SysFont("sans", 18),
            "pequena": pygame.font.SysFont("sans", 14),
            "mono": pygame.font.SysFont("monospace", 22, bold=True),
        }
        self.assets = {}
        self.sonidos = {}
        self.canal_musica = None
        self.musica_fondo = None
        self._cargar_assets()
        self._iniciar_musica()
        self.entrada = ""
        self.enfoque = False
        self.mensaje = "Escribe una contraseña que cumpla la misión para abrir un cofre."
        self.error = ""
        self.resultado = None
        self.animacion_hasta = 0
        self.animacion = ""
        self.sacudida = 0
        self.mostrar_ayuda = True
        self._crear_cofres()

    def _cargar_assets(self):
        scenes = self.raiz / "assets" / "scenes"
        # Fuente única de verdad: evita mezclar sprites antiguos de assets/sprites
        # con variantes nuevas que puedan existir en otras carpetas.
        sprites = self.raiz / "assets" / "generated" / "chests"
        audio = self.raiz / "assets" / "audio"
        for name in ("mazmorra", "abelardo_screamer", "abelardo_arresto", "abelardo_bomba"):
            path = scenes / f"{name}.png"
            if path.exists(): self.assets[name] = pygame.image.load(path).convert_alpha()
        for kind in ("común", "raro", "legendario", "maldito"):
            for state in ("closed", "attack", "open"):
                path = sprites / f"cofre_{kind}_{state}.png"
                if path.exists(): self.assets[f"cofre_{kind}_{state}"] = pygame.image.load(path).convert_alpha()
        for name in ("cofre_comun", "cofre_raro", "cofre_legendario", "cofre_maldito", "screamer", "arresto", "bomba", "game_over"):
            # Los audios personalizados MP3 tienen prioridad sobre los WAV de respaldo.
            for extension in ("mp3", "wav"):
                path = audio / f"{name}.{extension}"
                if path.exists():
                    self.sonidos[name] = pygame.mixer.Sound(path.as_posix())
                    break

    def _iniciar_musica(self):
        """Reproduce el soundtrack en un canal dedicado para que funcione en el EXE."""
        path = self.raiz / "assets" / "audio" / "tema_fondo.mp3"
        if path.exists():
            try:
                self.musica_fondo = pygame.mixer.Sound(path.as_posix())
                self.musica_fondo.set_volume(0.30)
                self.canal_musica = self.musica_fondo.play(loops=-1)
            except pygame.error:
                self.musica_fondo = None
                self.canal_musica = None

    def _crear_cofres(self):
        self.cofres = ["Común", "Raro", "Legendario", "Maldito", "Raro"]
        self.estados = ["closed"] * len(self.cofres)

    def texto(self, valor, pos, fuente="normal", color=None, superficie=None):
        superficie = superficie or self.pantalla
        superficie.blit(self.fuentes[fuente].render(str(valor), True, color or self.TEXTO), pos)

    def _sonar(self, evento):
        nombres = {"Común": "cofre_comun", "Raro": "cofre_raro", "Legendario": "cofre_legendario", "Maldito": "cofre_maldito", "screamer_abelardo": "screamer", "arresto_carcel": "arresto", "bomba_patria": "bomba", "game_over": "game_over"}
        sonido = self.sonidos.get(nombres.get(evento, evento))
        if sonido: sonido.play()

    def _dibujar_fondo(self, superficie):
        fondo = self.assets.get("mazmorra")
        if fondo: superficie.blit(pygame.transform.scale(fondo, (self.ANCHO, self.ALTO)), (0, 0))
        else: superficie.fill(self.BG)
        overlay = pygame.Surface((self.ANCHO, self.ALTO), pygame.SRCALPHA)
        overlay.fill((5, 4, 10, 105)); superficie.blit(overlay, (0, 0))

    def _dibujar_hud(self, superficie):
        estado = self.juego.obtener_estado()
        pygame.draw.rect(superficie, self.PANEL, (22, 18, 1056, 100), border_radius=8)
        pygame.draw.rect(superficie, self.BORDE, (22, 18, 1056, 100), 2, border_radius=8)
        self.texto("CAZADOR DE CONTRASEÑAS", (42, 30), "titulo", self.DORADO, superficie)
        self.texto(f"Ronda {estado['rondas_jugadas']:02d}", (44, 75), "pequena", superficie=superficie)
        self.texto(f"Puntos  {estado['puntos']}", (150, 75), "subtitulo", self.DORADO, superficie)
        self.texto("VIDA", (825, 31), "pequena", superficie=superficie)
        pygame.draw.rect(superficie, (52, 35, 46), (825, 57, 220, 20), border_radius=5)
        ancho = int(220 * max(0, estado["vida"]) / estado["vida_maxima"])
        pygame.draw.rect(superficie, self.ROJO if estado["vida"] < 35 else self.VERDE, (825, 57, ancho, 20), border_radius=5)
        self.texto(f"{estado['vida']} / {estado['vida_maxima']}", (900, 58), "pequena", superficie=superficie)
        if estado["encarcelado"]:
            self.texto(f"TRAS LAS REJAS · {estado['rondas_carcel']} ronda(s)", (565, 78), "pequena", self.ROJO, superficie)

    def _dibujar_cofres(self, superficie):
        base_x, y = 70, 175
        for i, (kind, state) in enumerate(zip(self.cofres, self.estados)):
            key = f"cofre_{kind.lower()}_{state}"
            img = self.assets.get(key) or self.assets.get(f"cofre_{kind.lower()}_closed")
            x = base_x + i * 202
            if img: superficie.blit(img, (x, y))
            pygame.draw.rect(superficie, self.BORDE if kind != "Maldito" else self.ROJO, (x, y+205, 175, 31), 2, border_radius=4)
            self.texto(kind.upper(), (x+12, y+210), "pequena", self.DORADO if kind != "Maldito" else self.ROJO, superficie)

    def _dibujar_mision(self, superficie):
        mision = self.juego.obtener_mision()
        pygame.draw.rect(superficie, (35, 28, 43), (22, 130, 1056, 34), border_radius=6)
        pygame.draw.rect(superficie, self.DORADO, (22, 130, 1056, 34), 1, border_radius=6)
        texto = f"MISIÓN {mision['numero']}: {mision['titulo']} · {mision['descripcion']}"
        self.texto(texto, (38, 139), "pequena", self.DORADO, superficie)

    def _dibujar_panel_control(self, superficie):
        pygame.draw.rect(superficie, self.PANEL, (45, 465, 1010, 205), border_radius=8)
        pygame.draw.rect(superficie, self.BORDE, (45, 465, 1010, 205), 2, border_radius=8)
        self.texto("ESCRIBE TU CONTRASEÑA", (70, 480), "subtitulo", superficie=superficie)
        caja = pygame.Rect(70, 515, 390, 45)
        pygame.draw.rect(superficie, (13, 12, 20), caja, border_radius=5)
        pygame.draw.rect(superficie, self.DORADO if self.enfoque else self.BORDE, caja, 2, border_radius=5)
        self.texto(self.entrada or "Abc123!", (84, 524), "mono", (170, 157, 164) if not self.entrada else self.TEXTO, superficie=superficie)
        boton = pygame.Rect(490, 515, 285, 45)
        pygame.draw.rect(superficie, self.ROJO, boton, border_radius=5)
        self.texto("PROBAR CONTRASEÑA [ENTER]", (508, 528), "pequena", (255, 235, 210), superficie)
        boton_azar = pygame.Rect(795, 515, 240, 45)
        pygame.draw.rect(superficie, (77, 50, 91), boton_azar, border_radius=5)
        self.texto("GENERAR ALEATORIA [G]", (808, 528), "pequena", (238, 225, 255), superficie)
        mensaje_color = self.ROJO if self.error else self.TEXTO
        self.texto(self.error or self.mensaje, (70, 580), "pequena", mensaje_color, superficie)
        self.texto("Reglas: 8+ caracteres · mayúscula · minúscula · número · símbolo · sin repetidos", (70, 605), "pequena", (190, 180, 172), superficie)
        self.texto("Más calidad = mejor cofre y más puntos. Tres fallos seguidos = cárcel.", (70, 628), "pequena", (190, 180, 172), superficie)
        self.texto("[ESC] salir   [R] reiniciar", (820, 648), "pequena", (170, 157, 164), superficie)

    def _dibujar_evento(self, superficie):
        if not self.animacion or time.time() > self.animacion_hasta: return
        img = self.assets.get({"screamer_abelardo": "abelardo_screamer", "arresto_carcel": "abelardo_arresto", "bomba_patria": "abelardo_bomba"}.get(self.animacion))
        if not img: return
        panel = pygame.Surface((470, 300), pygame.SRCALPHA); panel.fill((13, 9, 20, 235))
        pygame.draw.rect(panel, self.ROJO, panel.get_rect(), 4)
        panel.blit(pygame.transform.scale(img, (270, 205)), (100, 17))
        frase = "FIRME POR LA PATRIA" if self.animacion == "screamer_abelardo" else ("FIRMES POR LA PATRIA" if self.animacion == "bomba_patria" else "¡DETENIDO!")
        self.texto(frase, (38, 238), "subtitulo", self.DORADO, panel)
        superficie.blit(panel, (315 + random.randint(-self.sacudida, self.sacudida), 185 + random.randint(-self.sacudida, self.sacudida)))

    def _dibujar_ayuda(self, superficie):
        """Explica el objetivo antes de permitir la primera acción."""
        capa = pygame.Surface((self.ANCHO, self.ALTO), pygame.SRCALPHA)
        capa.fill((4, 3, 9, 205))
        superficie.blit(capa, (0, 0))
        panel = pygame.Rect(155, 72, 790, 555)
        pygame.draw.rect(superficie, self.PANEL, panel, border_radius=12)
        pygame.draw.rect(superficie, self.DORADO, panel, 3, border_radius=12)
        self.texto("CÓMO JUGAR", (420, 98), "titulo", self.DORADO, superficie)
        self.texto("OBJETIVO", (205, 158), "subtitulo", self.DORADO, superficie)
        self.texto("Escribe contraseñas seguras para superar misiones", (205, 190), "normal", superficie=superficie)
        self.texto("y conseguir cofres con más puntos.", (205, 216), "normal", superficie=superficie)
        self.texto("REGLAS DE LA CONTRASEÑA", (205, 265), "subtitulo", self.DORADO, superficie)
        reglas = (
            "• Mínimo 8 caracteres",
            "• Una mayúscula, una minúscula, un número y un símbolo",
            "• No se permiten caracteres repetidos",
        )
        for i, regla in enumerate(reglas):
            self.texto(regla, (225, 298 + i * 25), "normal", superficie=superficie)
        self.texto("COFRES Y RIESGO", (205, 390), "subtitulo", self.DORADO, superficie)
        self.texto("Común +10   ·   Raro +25   ·   Legendario +50", (225, 423), "normal", superficie=superficie)
        self.texto("Fallar: Cofre Maldito, -20 puntos y -15 de vida.", (225, 450), "normal", self.ROJO, superficie)
        self.texto("Tres fallos seguidos pueden enviarte a la cárcel.", (225, 477), "normal", self.ROJO, superficie)
        self.texto("Lee la misión de arriba, escribe tu clave y pulsa ENTER.", (225, 525), "normal", self.TEXTO, superficie)
        self.texto("También puedes pulsar G para generar una clave segura al azar.", (225, 552), "normal", self.TEXTO, superficie)
        self.texto("Pulsa ENTER, ESPACIO o haz clic para comenzar", (330, 590), "subtitulo", self.DORADO, superficie)

    def _dibujar_game_over(self, superficie):
        img = self.assets.get("abelardo_arresto")
        if img: superficie.blit(pygame.transform.scale(img, (self.ANCHO, self.ALTO)), (0, 0))
        else: superficie.fill(self.BG)
        capa = pygame.Surface((self.ANCHO, self.ALTO), pygame.SRCALPHA); capa.fill((5, 3, 9, 170)); superficie.blit(capa, (0, 0))
        self.texto("GAME OVER", (390, 180), "titulo", self.ROJO, superficie)
        self.texto("CREISTE QUE TE IBAS A SALIR CON LA TUYA,", (205, 270), "subtitulo", self.TEXTO, superficie)
        self.texto("BIENVENIDO A LA PATRIA MILAGRO", (280, 305), "subtitulo", self.DORADO, superficie)
        self.texto(f"PUNTAJE FINAL  {self.juego.obtener_estado()['puntos']}", (435, 385), "subtitulo", self.TEXTO, superficie)
        self.texto("[R] reiniciar partida     [ESC] salir", (370, 480), "normal", self.TEXTO, superficie)

    def jugar(self):
        corriendo = True
        while corriendo:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT: corriendo = False
                elif self.mostrar_ayuda:
                    if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.mostrar_ayuda = False
                    elif evento.type == pygame.MOUSEBUTTONDOWN:
                        self.mostrar_ayuda = False
                    continue
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE: corriendo = False
                    elif evento.key == pygame.K_r:
                        self.juego.reiniciar_juego(); self.resultado = None; self.error = ""; self.mensaje = "Partida reiniciada."; self._crear_cofres()
                    elif evento.key == pygame.K_g:
                        self._generar_aleatoria()
                    elif evento.key == pygame.K_RETURN and not self.juego.juego_terminado: self._jugar_ronda()
                    elif self.enfoque:
                        if evento.key == pygame.K_BACKSPACE: self.entrada = self.entrada[:-1]
                        elif evento.unicode.isprintable() and len(self.entrada) < 32: self.entrada += evento.unicode
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    self.enfoque = pygame.Rect(70, 515, 390, 45).collidepoint(evento.pos)
                    if pygame.Rect(490, 515, 285, 45).collidepoint(evento.pos) and not self.juego.juego_terminado: self._jugar_ronda()
                    elif pygame.Rect(795, 515, 240, 45).collidepoint(evento.pos) and not self.juego.juego_terminado: self._generar_aleatoria()
            superficie = pygame.Surface((self.ANCHO, self.ALTO))
            if self.juego.juego_terminado: self._dibujar_game_over(superficie)
            else:
                self._dibujar_fondo(superficie); self._dibujar_hud(superficie); self._dibujar_mision(superficie); self._dibujar_cofres(superficie); self._dibujar_panel_control(superficie); self._dibujar_evento(superficie)
            if self.mostrar_ayuda: self._dibujar_ayuda(superficie)
            self.pantalla.blit(superficie, (0, 0)); pygame.display.flip(); self.reloj.tick(self.FPS)
        if self.canal_musica:
            self.canal_musica.stop()
        pygame.quit()

    def _jugar_ronda(self):
        if not self.entrada:
            self.error = "Escribe una contraseña antes de probarla."
            return
        resultado = self.juego.jugar_ronda(None, self.entrada)
        self.resultado = resultado; self.error = resultado.mensaje_error
        self.mensaje = resultado.mensaje_pantalla or "La ronda terminó."
        self.estados = ["closed"] * len(self.cofres)
        if resultado.tipo_cofre in self.cofres:
            idx = self.cofres.index(resultado.tipo_cofre); self.estados[idx] = "open" if resultado.exito else "attack"
        self.animacion = resultado.evento_especial if resultado.evento_especial in ("screamer_abelardo", "arresto_carcel", "bomba_patria") else ""
        self.animacion_hasta = time.time() + (2.0 if self.animacion else 0)
        self.sacudida = 8 if self.animacion == "screamer_abelardo" else 0
        self._sonar(resultado.evento_especial if resultado.evento_especial != "ninguno" else resultado.tipo_cofre)
        if resultado.exito:
            self.entrada = ""

    def _generar_aleatoria(self):
        """Rellena el campo con una clave impredecible sin jugar la ronda todavía."""
        self.entrada = self.juego.generar_contrasena_aleatoria()
        self.enfoque = False
        self.error = ""
        self.mensaje = "Clave generada con aleatoriedad segura. Pulsa ENTER para probarla."
