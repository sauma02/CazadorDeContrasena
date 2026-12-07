# Cazador de Contraseñas

Interfaz 2D Pixel Art Dungeon Dark Goth construida con Pygame y conectada al controlador MVC existente.

## Ejecutar

```bash
python3 -m pip install -r requirements.txt
python3 ejecutar_juego.py
```

`ejecutar_juego.py` genera automáticamente los assets si faltan. `main.py` sigue disponible como entrada alternativa.

Controles: escribe la longitud (mínimo 8), pulsa `Enter` o el botón para jugar; `R` reinicia y `Esc` sale.

La vista consume `ResultadoRonda` y `obtener_estado()` de `controllers/juego_cazador.py`. La lógica de validación, cofres, puntos, daño, arresto, bomba y game over permanece en el backend.
