# Informe de mejora de la mecánica de juego

## Proyecto

**Cazador de Contraseñas**  
**Autoría:** Jose David Sauma Zaretsky  
**Interfaz:** Pygame 2D pixel art  
**Fecha:** 7 de diciembre de 2026

## 1. Problema identificado

La versión anterior pedía únicamente una longitud. El programa generaba la contraseña automáticamente, por lo que el jugador no tomaba una decisión de seguridad ni entendía qué estaba intentando conseguir. Además, elegir una longitud grande era casi siempre la mejor estrategia, así que la mecánica no ofrecía un reto real.

## 2. Objetivo de la modificación

La partida ahora tiene un objetivo visible y progresivo: el jugador debe escribir sus propias contraseñas y superar misiones de seguridad. La calidad de la contraseña determina el cofre y la recompensa.

Para conservar el principio de aleatoriedad del proyecto, la interfaz también ofrece un modo aleatorio. Con `G` o el botón correspondiente, el controlador genera una contraseña mediante `SystemRandom`, usando la longitud mínima de la misión actual. La clave se muestra antes de jugar la ronda, de modo que el jugador puede observar el resultado aleatorio, modificarlo si quiere y luego probarlo.

El flujo actual es:

1. La interfaz muestra la misión activa.
2. El jugador escribe una contraseña completa.
3. El controlador valida la contraseña y comprueba los requisitos adicionales de la misión.
4. Una contraseña válida abre un cofre según su calidad y otorga puntos.
5. Una contraseña inválida o que no cumple la misión produce un Cofre Maldito, resta puntos y causa daño.
6. Tres cofres malditos consecutivos pueden enviar al cazador a la cárcel.

## 3. Reglas visibles en pantalla

Toda contraseña debe cumplir las reglas generales:

- Mínimo de 8 caracteres.
- Al menos una letra mayúscula.
- Al menos una letra minúscula.
- Al menos un número.
- Al menos un símbolo especial.
- No puede repetir caracteres.

Las misiones progresivas añaden requisitos:

- **Misión 1 — Ritual de entrada:** mínimo 8 caracteres, 1 número y 1 símbolo.
- **Misión 2 — Cámara blindada:** mínimo 12 caracteres, 2 números y 2 símbolos.
- **Misión 3 — Trono del abismo:** mínimo 16 caracteres, 3 números y 3 símbolos.

Después de superar la tercera misión, la secuencia vuelve a la primera para permitir una partida continua. Si una misión falla, se mantiene activa para que el jugador pueda intentarla de nuevo, aunque el fallo sí cuenta como ronda perdida.

## 4. Recompensas

La puntuación se calcula a partir de la longitud y la variedad de la contraseña. Los umbrales actuales son:

- **Cofre Común:** contraseña válida con calidad inferior a 60; recompensa de 10 puntos.
- **Cofre Raro:** calidad desde 60; recompensa de 25 puntos.
- **Cofre Legendario:** calidad desde 80; recompensa de 50 puntos.
- **Cofre Maldito:** contraseña inválida o misión incumplida; resta 20 puntos y 15 de vida.

También pueden ocurrir eventos aleatorios: bomba de la patria, captura policial, arresto y game over.

## 5. Cambios técnicos

### Controlador MVC

Se añadió el objeto inmutable `Mision`, junto con tres misiones progresivas y el método `obtener_mision()`. La misión pertenece al controlador, por lo que la vista no duplica las reglas.

`JuegoCazador._ronda_normal()` ahora recibe la contraseña escrita mediante `password_usuario`, valida las reglas generales con `Contraseña` y comprueba los requisitos específicos mediante `_motivo_mision()`. Cuando la misión se supera, el controlador avanza a la siguiente.

La entrada automática anterior se conserva para compatibilidad con el modo consola y pruebas internas, pero la interfaz Pygame utiliza la contraseña introducida por el jugador.

El nuevo método `generar_contrasena_aleatoria()` pertenece al controlador. La vista no implementa el algoritmo de aleatoriedad: solo solicita la clave y la coloca en el campo de entrada. `Contraseña.generar()` usa `random.SystemRandom`, selecciona las categorías obligatorias y completa el resto mediante muestreo sin repetición.

### Interfaz Pygame

La pantalla ahora muestra:

- La misión actual y sus requisitos.
- Un campo de texto para escribir una contraseña completa.
- Un botón `PROBAR CONTRASEÑA [ENTER]`.
- Las reglas generales de seguridad.
- La relación entre calidad, cofres y puntos.
- La consecuencia de acumular tres fallos.
- El botón `GENERAR ALEATORIA [G]` y la confirmación de que la clave fue generada con aleatoriedad segura.

El campo acepta letras, números y símbolos, con un máximo de 32 caracteres. Al completar una misión, el campo se limpia para preparar la siguiente ronda.

### Documentación

Se actualizó el manual de usuario para sustituir las instrucciones basadas únicamente en longitud por el flujo de misiones y contraseñas creadas por el jugador.

## 6. Verificación

Se ejecutaron las pruebas automáticas existentes del controlador, la compilación sintáctica de los módulos Python y una comprobación específica de misión con contraseñas válidas e inválidas. También se verificó que el repositorio no contenga cambios sin registrar antes de publicar el commit.

## 7. Resultado esperado para el jugador

La gracia del juego es elegir entre construir una contraseña bajo presión o dejar que el generador seguro produzca una clave impredecible. El jugador debe leer la misión, decidir si acepta o modifica la clave aleatoria, equilibrar longitud y variedad, y aceptar el riesgo de recibir un cofre maldito si escribe una clave incompleta. Así la longitud vuelve a tener dos funciones: fija el tamaño de una clave generada al azar y establece una exigencia de seguridad para el modo manual.
