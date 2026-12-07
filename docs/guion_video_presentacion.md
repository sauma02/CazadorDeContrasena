# Guion para el video de presentación

## Cazador de Contraseñas

**Duración estimada:** 6 minutos y 30 segundos  
**Duración máxima solicitada:** 8 minutos  
**Autor:** Jose David Sauma Zaretsky

> Recomendación: graba la pantalla del proyecto y tu voz. No es necesario leer cada línea del código; muestra las partes importantes y explica qué responsabilidad cumple cada archivo.

---

## 0:00–0:30 — Presentación

**En pantalla:** portada del proyecto o el repositorio de GitHub.

**Texto hablado:**

> Hola. Mi nombre es Jose David Sauma Zaretsky y voy a presentar mi proyecto **Cazador de Contraseñas**, un juego desarrollado en Python con Pygame y organizado con una arquitectura MVC: modelo, vista y controlador.
>
> El objetivo del juego es construir o generar contraseñas seguras para superar misiones, abrir cofres y obtener puntos. El proyecto también demuestra validación de datos, generación aleatoria segura, manejo de errores, eventos aleatorios y empaquetado para Windows.

---

## 0:30–1:20 — Objetivo y reglas del juego

**En pantalla:** ejecutar `ejecutar_juego.py` o abrir el `.exe` y mostrar la ventana inicial de ayuda.

**Texto hablado:**

> Al iniciar aparece una ventana de ayuda que explica el objetivo y las reglas.
>
> Una contraseña válida debe tener mínimo ocho caracteres, una letra mayúscula, una letra minúscula, un número, un símbolo especial y no puede repetir caracteres.
>
> El juego tiene tres misiones progresivas. La primera exige mínimo ocho caracteres, un número y un símbolo. La segunda exige doce caracteres, dos números y dos símbolos. La tercera exige dieciséis caracteres, tres números y tres símbolos.
>
> Según la calidad de la contraseña se obtiene un cofre Común, Raro o Legendario. Si la contraseña es inválida o no cumple la misión, aparece un Cofre Maldito, se pierden puntos y se reduce la vida del jugador.

**Acción:** pulsar `Enter`, `Espacio` o hacer clic para cerrar la ayuda.

---

## 1:20–2:10 — Arquitectura MVC

**En pantalla:** mostrar en el editor las carpetas `cazador/models`, `cazador/views` y `cazador/controllers`.

**Texto hablado:**

> El proyecto está separado en tres partes.
>
> En el **modelo** están las reglas del dominio. `contrasena.py` valida y genera las contraseñas. `cofre.py` define los tipos de cofre y sus recompensas. `cazador.py` mantiene la vida, los puntos, las rondas, la cárcel y los cofres malditos consecutivos.
>
> En el **controlador**, `juego_cazador.py`, se coordina toda la partida. Este archivo recibe la contraseña, llama al modelo para validarla, comprueba la misión, calcula la calidad y devuelve un objeto `ResultadoRonda` con lo ocurrido.
>
> En la **vista**, `vista_pygame.py`, se dibujan la mazmorra, los cofres, la misión, los mensajes, los eventos y los controles. La vista no decide las reglas: solamente muestra la información que entrega el controlador.

---

## 2:10–3:10 — Aleatoriedad y generación segura

**En pantalla:** mostrar `cazador/models/contrasena.py`, especialmente `generar()` y `calcular_puntaje()`. Luego volver al juego.

**Texto hablado:**

> La aleatoriedad está implementada en `Contraseña.generar()`.
>
> El código utiliza `random.SystemRandom`, que obtiene valores aleatorios del sistema operativo y es más apropiado para generar contraseñas que un generador pseudoaleatorio común.
>
> Primero se selecciona obligatoriamente una mayúscula, una minúscula, un número y un símbolo. Después se completa la longitud restante mediante una selección sin repetición. Finalmente se mezclan los caracteres para que las categorías no aparezcan siempre en el mismo orden.
>
> Para demostrar esta parte en el juego, existe el botón **GENERAR ALEATORIA [G]**. Voy a pulsar `G` dos veces y se puede observar que las claves generadas son distintas.

**Acción en pantalla:**

1. Pulsar `G` y mostrar una contraseña generada.
2. Pulsar `Enter` para probarla.
3. Volver a pulsar `G` después de la ronda y mostrar otra contraseña diferente.

**Texto hablado adicional:**

> La generación aleatoria no abre automáticamente el cofre. Primero coloca la clave en el campo de entrada y el jugador pulsa `Enter` para probarla. De esta forma se puede observar la clave generada y también modificarla manualmente si se quiere.

---

## 3:10–4:15 — Ejecución del modo manual y validación

**En pantalla:** escribir una contraseña manualmente.

**Texto hablado:**

> También existe un modo manual. En este modo el jugador decide qué contraseña escribir.
>
> Voy a probar una clave válida para la primera misión. Por ejemplo: `Abcdef12!`. Tiene mayúscula, minúsculas, números, un símbolo y no repite caracteres.

**Acción:** escribir `Abcdef12!` y pulsar `Enter`.

> El controlador valida la clave y muestra el resultado. La misión se supera y el juego avanza a la siguiente.
>
> Ahora voy a provocar un error escribiendo una clave demasiado corta o sin los requisitos necesarios.

**Acción:** escribir, por ejemplo, `abc123` y pulsar `Enter`.

> El sistema no se cierra ni genera una excepción visible para el usuario. El controlador captura el error, muestra el motivo, abre el Cofre Maldito y aplica la penalización.
>
> Esta validación está centralizada en el modelo y las misiones están centralizadas en el controlador. Por eso la interfaz no duplica la lógica.

---

## 4:15–5:10 — Cofres, puntos y eventos

**En pantalla:** mostrar los cofres y, si es posible, provocar un evento o enseñar la lógica correspondiente.

**Texto hablado:**

> La calidad de la contraseña determina el tipo de cofre. Las claves válidas de calidad básica abren un Cofre Común y dan diez puntos. Una calidad superior abre un Cofre Raro y da veinticinco puntos. Una clave de calidad alta abre un Cofre Legendario y da cincuenta puntos.
>
> Los fallos producen un Cofre Maldito, que resta veinte puntos y quince de vida. Después de tres cofres malditos consecutivos el jugador puede ser arrestado y queda algunas rondas en la cárcel.
>
> También existen eventos aleatorios como la bomba de la patria y una captura policial. Estos eventos utilizan el generador aleatorio del controlador y producen cambios en la vida o en el estado del jugador.
>
> Cada evento tiene una imagen y un audio independiente. El soundtrack se reproduce en bucle mediante un canal de audio separado para que no bloquee los efectos de los cofres o de los eventos.

---

## 5:10–5:45 — Game over y recursos

**En pantalla:** mostrar la escena de Abelardo tras las rejas, los assets y el manual.

**Texto hablado:**

> Cuando la vida llega a cero aparece la pantalla de game over con Abelardo tras las rejas. La partida puede reiniciarse con la tecla `R`.
>
> Los assets actuales están organizados en `assets/generated/chests` para los cofres, `assets/scenes` para las escenas y `assets/audio` para la música y los efectos. Se eliminaron las versiones antiguas de los cofres para evitar que se mezclaran diseños viejos y nuevos.
>
> El manual explica las reglas, las misiones, los controles, los eventos y la procedencia de los recursos.

---

## 5:45–6:20 — Ejecución y distribución

**En pantalla:** mostrar `ejecutar_juego.py`, el workflow y el ejecutable.

**Texto hablado:**

> Para ejecutar el proyecto desde Python se puede usar `ejecutar_juego.py`. Este archivo prepara las dependencias y arranca el juego.
>
> También existe un workflow de GitHub Actions que compila un ejecutable Windows con PyInstaller. El resultado es un archivo `.exe` que incluye el código, las imágenes y los audios, por lo que el usuario final no necesita instalar Python ni Pygame.
>
> El ejecutable todavía debe firmarse digitalmente para evitar las advertencias de SmartScreen en equipos externos. El repositorio ya tiene preparada una integración opcional con SignPath Foundation para ese proceso.

---

## 6:20–6:40 — Cierre

**En pantalla:** juego funcionando o repositorio.

**Texto hablado:**

> En conclusión, Cazador de Contraseñas combina validación de seguridad, generación aleatoria con `SystemRandom`, misiones progresivas, recompensas, eventos aleatorios y una interfaz gráfica en Pygame.
>
> El jugador puede crear su propia contraseña o utilizar el modo aleatorio seguro. La calidad de la clave afecta directamente el cofre, los puntos y la supervivencia dentro de la mazmorra.
>
> Muchas gracias.

---

## Lista de comprobación antes de subir a YouTube

- Mantener el video entre 6 y 7 minutos para no superar los 8 minutos.
- Grabar la voz con volumen claro y sin música demasiado alta.
- Mostrar el nombre del proyecto y la autoría.
- Mostrar brevemente el código, sin leerlo línea por línea.
- Ejecutar el juego y demostrar el modo manual y el modo aleatorio con `G`.
- Mostrar al menos una misión superada y un error de validación.
- Comprobar que el video sea **Público**, no privado ni oculto.
- Copiar el enlace público de YouTube y entregarlo junto con el proyecto.
