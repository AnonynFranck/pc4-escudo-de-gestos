# Escudo de Gestos — videojuego con MediaPipe (PC4)

Defiende la ciudad durante **5 minutos** usando solo tu mano frente a la webcam.

- **Mueve la mano** a izquierda o derecha para apuntar el cañón.
- **Haz el gesto del mismo color** que el meteoro para destruirlo:

| Gesto | Color | Tecla de respaldo |
| --- | --- | --- |
| ✊ Puño | rojo | 1 |
| ✋ Palma abierta | azul | 2 |
| ✌️ Victoria | verde | 3 |
| 👍 Pulgar arriba | amarillo | 4 |

El gesto equivocado rebota y rompe tu combo. Si un meteoro toca el suelo, el escudo pierde energía, y si se rompe pierdes 500 puntos. La partida tiene 4 fases: cada una suma gestos y acelera los meteoros. En el último minuto los puntos valen el doble.

## Instalación (Windows 11)

Necesitas Python 3.12 de 64 bits. Abre PowerShell en esta carpeta:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Instalación (Linux / macOS)

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Opciones

| Comando | Para qué |
| --- | --- |
| `python main.py` | Partida normal de 5 minutos |
| `python main.py --duracion 60` | Ensayo rápido de 1 minuto (las 4 fases se reparten igual) |
| `python main.py --camara 1` | Usar otra cámara |
| `python main.py --sin-silueta` | Desactiva la segmentación si la PC va lenta |
| `python main.py --sin-camara` | Solo teclado (flechas y teclas 1-4) |

Controles: **Enter** (o mantener la palma 1,5 s) para empezar, **P** para pausar y **Esc** para salir.

## Cómo está hecho

```
main.py              argumentos y arranque
game.py              bucle del juego y estados (menú, jugando, pausa, resultados)
config.py            constantes
core/                lógica pura y probada: gestos, fases, puntaje, récord
vision/camera.py     captura de la webcam en un hilo aparte
vision/tracker.py    MediaPipe: Gesture Recognizer + Selfie Segmenter
vision/source.py     fuente de visión (cámara real o modo teclado)
entities/            cañón, meteoros, disparos, efectos
ui/                  HUD, pantallas, íconos de manos y vista de la IA
models/              modelos .task/.tflite de MediaPipe (licencia Apache 2.0)
tests/               pruebas automáticas (pytest)
```

Flujo por fotograma: cámara → espejo → RGB → **Gesture Recognizer** (detector de palma, 21 landmarks y clasificador de gesto) → estabilizador temporal (3 fotogramas iguales) → arma activa y posición X del cañón. En paralelo, cada 2 fotogramas, el **Selfie Segmenter** separa a la persona del fondo y dibuja su silueta como un holograma.

## Pruebas

```bash
pip install pytest pytest-cov
python -m pytest --cov=. -q
```

## Créditos

Modelos: Google MediaPipe (`gesture_recognizer.task`, `selfie_segmenter.tflite`), licencia Apache 2.0 (ver `models/LICENSE.txt`). Los gráficos se dibujan con código, sin imágenes externas.
