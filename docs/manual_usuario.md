# Manual de Usuario
## Cazador de Contraseñas

![Captura de la interfaz](captura_interfaz.png)

**Autoría:** Jose David Sauma Zaretsky  
**Arte gráfico generado con asistencia de:** Manus  
**Complementado con la ayuda de:** Manus, Gemini y Claude  
**Versión:** 1.0 · Interfaz Pygame 2D Pixel Art

---

## 1. Descripción del juego

*Cazador de Contraseñas* es un juego de mazmorra en el que el jugador crea sus propias contraseñas para superar misiones de seguridad. Cada ronda puede abrir un cofre Común, Raro o Legendario según la calidad de la contraseña; si la entrada incumple las reglas o la misión, aparece un Cofre Maldito con daño para el cazador. La interfaz presenta el estado de la partida sin duplicar la lógica del backend MVC.

La estética utiliza pixel art de mazmorra dark goth con acabado de alta densidad: piedra húmeda, sombras profundas, iluminación cálida de antorchas, púrpuras apagados, carmesí y dorado envejecido. El acabado se refinó tomando como referencia general la lectura de siluetas, materiales y contraste de juegos de mazmorra pixel art, sin copiar sprites de Terraria ni de otros juegos.

## 2. Requisitos e instalación

1. Tener Python 3.10 o superior.
2. Abrir una terminal en la carpeta raíz del proyecto.
3. Instalar las dependencias:

```bash
python3 -m pip install -r requirements.txt
```

4. Iniciar el juego desde un único archivo:

```bash
python3 ejecutar_juego.py
```

El lanzador prepara automáticamente los assets si no existen y abre la ventana del juego. `main.py` continúa disponible como punto de entrada alternativo.

Los recursos se guardan en `assets/sprites/`, `assets/scenes/` y `assets/audio/`, por lo que el juego no depende de archivos remotos.

## 3. Pantalla principal

![Interfaz principal](captura_interfaz.png)

Al abrir el juego aparece una ventana de bienvenida con el objetivo, las reglas, las recompensas y las penalizaciones. Pulsa `Enter`, `Espacio` o haz clic para cerrarla y comenzar la partida.

### 3.1 Encabezado y estado

En la parte superior se muestra el título, el número de ronda, los puntos acumulados y la barra de vida. La vida es controlada exclusivamente por `JuegoCazador`.

La partida reproduce `tema_fondo.mp3` en bucle mediante un canal de audio dedicado, a volumen reducido. Los efectos de cofres y eventos especiales se mantienen separados para que puedan escucharse sobre la música incluso en el ejecutable de Windows.

### 3.2 Fila de cofres

La fila central muestra cinco cofres decorativos que representan los estados visuales disponibles. El controlador determina cuál se abre:

![Cofres pixel art](../assets/generated/chest_atlas.png)

- **Común:** recompensa básica de 10 puntos.
- **Raro:** recompensa de 25 puntos.
- **Legendario:** recompensa de 50 puntos.
- **Maldito:** resta puntos y causa daño.

Cuando se juega una ronda, el cofre correspondiente cambia a estado `open` o `attack`.

### 3.3 Misión y campo de contraseña

La franja de misión explica el objetivo de la ronda. El campo de entrada permite escribir la contraseña completa; la vista la envía directamente a `jugar_ronda(password_usuario=...)` y el controlador realiza toda la validación.

El juego tiene dos formas de crear la clave:

- **Modo manual:** escribe tu propia contraseña y decide qué caracteres usar.
- **Modo aleatorio:** pulsa el botón **GENERAR ALEATORIA [G]** o la tecla `G`. El controlador usa `SystemRandom` para escoger una contraseña impredecible con la longitud mínima de la misión actual. La clave aparece en el campo y debes pulsar `Enter` para probarla.

La aleatoriedad está en la selección de cada carácter del modo aleatorio. La contraseña no se repite de forma predecible y siempre incluye las categorías de seguridad necesarias; después se evalúa contra la misión y la calidad decide el cofre.

Las misiones progresivas son:

1. **Ritual de entrada:** mínimo 8 caracteres, 1 número y 1 símbolo.
2. **Cámara blindada:** mínimo 12 caracteres, 2 números y 2 símbolos.
3. **Trono del abismo:** mínimo 16 caracteres, 3 números y 3 símbolos.

Al superar una misión se pasa a la siguiente. Al fallarla, se conserva para volver a intentarla, pero el error cuenta para la racha de cofres malditos.

### 3.4 Mensaje de ronda

El panel inferior muestra el mensaje devuelto por el backend: recompensa, daño, cárcel, bomba o error de entrada. Si se escribe un dato inválido, la ventana permanece abierta y el mensaje aparece en color rojo.

## 4. Cómo jugar

1. Lee la misión que aparece debajo del encabezado.
2. Haz clic en el campo **ESCRIBE TU CONTRASEÑA**.
3. Escribe una contraseña que cumpla la misión, por ejemplo `Abcdef12!` para la primera.
4. Pulsa `Enter` o el botón **PROBAR CONTRASEÑA**.
5. Lee el resultado, el tipo de cofre, los puntos y la vida en el HUD.
6. Continúa con misiones más difíciles hasta conseguir una recompensa alta o perder toda la vida.

Para usar el modo aleatorio, pulsa `G`, observa la contraseña generada y luego pulsa `Enter`. También puedes modificarla manualmente antes de probarla.

Toda contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula, un número, un símbolo especial y ningún carácter repetido. La misión puede exigir una longitud o cantidad de símbolos/números mayor.

## 5. Eventos especiales

### Cofre Maldito y screamer

Una contraseña inválida produce un Cofre Maldito. La pantalla puede mostrar la escena pixel art de Abelardo de la Espriella con el texto exacto **“FIRME POR LA PATRIA”**, sacudida visual y el audio personalizado `screamer.mp3`.

![Escena screamer](../assets/generated/abelardo_screamer_frenton_extremo.png)

### Arresto y cárcel

Después de tres cofres malditos seguidos, o por una captura aleatoria, el cazador queda encarcelado. En las rondas de cárcel no se abren cofres; el HUD indica cuántas rondas faltan y se reproduce `arresto.mp3` al ser detenido.

![Escena de arresto](../assets/generated/abelardo_events_frenton_extremo.png)

### Bomba de la patria

En ciertas rondas puede ocurrir `bomba_patria`. Se muestra la escena correspondiente, el texto **“FIRMES POR LA PATRIA”**, el audio `screamer.mp3` y reducción de vida.

![Escena de bomba](../assets/scenes/abelardo_bomba.png)

## 6. Derrota y reinicio

Cuando la vida llega a cero, el juego muestra a Abelardo tras las rejas y la pantalla de derrota con el texto exacto:

> CREISTE QUE TE IBAS A SALIR CON LA TUYA, BIENVENIDO A LA PATRIA MILAGRO

También se muestra el puntaje final. Pulsa `R` para llamar a `reiniciar_estado()` mediante el controlador y comenzar una nueva partida.

![Pantalla de derrota con Abelardo tras las rejas](../assets/scenes/abelardo_arresto.png)

## 7. Controles

| Acción | Control |
|---|---|
| Escribir longitud | Campo de entrada |
| Jugar ronda | `Enter` o botón **ABRIR COFRE** |
| Reiniciar partida | `R` |
| Salir limpiamente | `Esc` o cerrar la ventana |
|

## 8. Organización técnica

- `main.py`: punto de entrada limpio.
- `cazador/views/vista_pygame.py`: toda la interfaz, renderizado, animaciones, audio e interacción.
- `cazador/controllers/juego_cazador.py`: controlador MVC existente; entrega `ResultadoRonda` y `obtener_estado()`.
- `cazador/models/`: reglas de cazador, cofres y contraseñas.
- `assets/generated/chests/`: única fuente de los estados visuales de los cofres.
- `assets/scenes/abelardo_arresto.png`: escena usada también como fondo de game over.
- `assets/scenes/`: mazmorra, escenas especiales y derrota.
- `assets/audio/`: efectos `.wav` locales.
- `tools/generar_assets.py`: generador reproducible de los recursos pixel art y sonido.

La vista no modifica las reglas de generación, validación, puntos, daño, cárcel o game over. Solo transforma los resultados del controlador en elementos visuales y sonoros.

## 9. Referencias visuales y procedencia del arte

Se consultó la página pública de [De La Espriella Collection](https://www.delaespriellacollection.com/abelardo-de-la-espriella) para reconocer rasgos generales de identidad pública de Abelardo de la Espriella. También se revisó el catálogo de [assets de dungeon pixel art de itch.io](https://itch.io/game-assets/new-and-popular/tag-dungeon/tag-pixel-art) para estudiar convenciones de lectura de cofres, iluminación y composición. La referencia de cofres de [Terraria Wiki](https://terraria.wiki.gg/wiki/Chests) se utilizó únicamente como referencia conceptual de variedades y estados de cofres.

Los archivos finales de `assets/` fueron generados con asistencia de **Manus** y adaptados específicamente para este proyecto. La generación visual incluyó la versión satírica de Abelardo como presidente, con una frente deliberadamente muy alargada y ancha en la punta. No se copiaron sprites, texturas ni archivos de Terraria, itch.io u otra propiedad de terceros. Las imágenes de Abelardo son una representación caricaturesca pixel art para el contexto del juego, no fotografías reutilizadas.

## 10. Solución de problemas

- **No aparecen imágenes:** ejecuta `python3 tools/generar_assets.py` desde la raíz del proyecto.
- **No inicia Pygame:** instala dependencias con `python3 -m pip install -r requirements.txt`.
- **El mensaje dice que la misión no se cumple:** revisa la longitud mínima y la cantidad de números y símbolos mostradas en la franja de misión.
- **La partida terminó:** pulsa `R` para reiniciar.
- **No se escucha sonido:** revisa el volumen del sistema; los archivos están en `assets/audio/` y son opcionales para la lógica.

---

**Nota de autoría y asistencia:** el proyecto y su adaptación visual son de autoría de **Jose David Sauma Zaretsky**. El arte gráfico fue generado con asistencia de **Manus**. El desarrollo fue complementado con asistencia de **Manus, Gemini y Claude**.
