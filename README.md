# Cazador de Contraseñas

Interfaz 2D Pixel Art Dungeon Dark Goth construida con Pygame y conectada al controlador MVC existente.

## Ejecutar

```bash
python3 -m pip install -r requirements.txt
python3 ejecutar_juego.py
```

`ejecutar_juego.py` genera automáticamente los assets si faltan. `main.py` sigue disponible como entrada alternativa.

## Ejecutable para Windows

El workflow de GitHub Actions `.github/workflows/build-windows.yml` compila automáticamente `CazadorDeContrasenas.exe` en un runner Windows. En GitHub, abre la pestaña **Actions**, selecciona **Construir ejecutable Windows**, inicia el workflow y descarga el artefacto **CazadorDeContrasenas-Windows**. En el equipo destino solo hay que descomprimir y ejecutar el `.exe`; no se necesita instalar Python ni Pygame.

Controles: escribe la longitud (mínimo 8), pulsa `Enter` o el botón para jugar; `R` reinicia y `Esc` sale.

La vista consume `ResultadoRonda` y `obtener_estado()` de `controllers/juego_cazador.py`. La lógica de validación, cofres, puntos, daño, arresto, bomba y game over permanece en el backend.
