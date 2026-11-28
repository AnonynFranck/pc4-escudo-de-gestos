# 🧭 Guía fácil de la PC4: de dónde viene tu proyecto (explicado desde cero)

---

## 0. ¿Qué te piden? (en simple)

| Te piden | Qué significa | Ya está en esta carpeta |
|---|---|---|
| Un **videojuego de 5 minutos** con **MediaPipe** | La partida debe durar 5 min y usar la cámara + IA de Google | `PC4_Nombre_Apellido/` (código) |
| **Exponer el código** (8 pts) | Explicar en clase cómo funciona por dentro | Esta guía + `SPEECH_Exposicion.txt` |
| **Código** en `.zip` (5 pts) | Comprimir la carpeta del juego | `PC4_Nombre_Apellido.zip` |
| **Informe** `.docx` (7 pts) | Problema, justificación y solución | `PC4_Informe_Nombre_Apellido.docx` |
| **Demostración** con un compañero **de otro equipo** | Alguien que no hizo el juego debe poder jugarlo | El juego empieza con solo mostrar la palma |

---

## 1. ¿De qué trata la "Demo Cohetes" del profe?

Es un jueguito hecho con **pygame** (librería para hacer juegos en Python) + **MediaPipe**:

- Tú eres un **cohete** abajo de la pantalla. Del cielo caen **misiles**.
- **Inclinas la cabeza** a la izquierda o derecha y el cohete se mueve hacia ese lado.
- Si un misil te toca → **GAME OVER**. Cada vez el juego va más rápido.

¿Cómo sabe hacia dónde inclinas la cabeza?

1. La webcam toma una foto (fotograma) ~30 veces por segundo.
2. **MediaPipe Face Landmarker** (un modelo de IA ya entrenado) encuentra tu cara y le pone **478 puntitos** (landmarks): ojos, nariz, boca…
3. El código toma solo **2 puntitos**: el **10 (frente)** y el **152 (mentón)**, traza una línea entre ellos y mide su **ángulo**.
   - Cabeza recta → línea vertical (90°) → el cohete no se mueve.
   - Cabeza inclinada 20° → velocidad máxima hacia ese lado.

👉 **La idea clave que el profe quería mostrar:** *la IA convierte una imagen en números (puntos), y con esos números controlas un juego.* Tu proyecto hace lo mismo pero con la **mano**, y más cosas.

---

## 2. La ruta de aprendizaje del curso (desde cero)

Piensa en el curso como una escalera. Cada escalón responde una pregunta más difícil sobre una imagen:

```
 ① ¿Qué es una imagen?            → una tabla de números (píxeles)
 ② ¿QUÉ hay en la imagen?          → CNN (clasificación)            ← tu PC3 (logos)
 ③ ¿QUÉ hay y DÓNDE está?          → Faster R-CNN, YOLO (detección)   ← semanas 12-13
 ④ ¿A qué objeto pertenece CADA píxel? → Segmentación (Detectron2)  ← semana 12
 ⑤ ¿Dónde están las articulaciones? → Landmarks (MediaPipe)          ← Demo Cohetes
 ⑥ ¿Puedo CREAR imágenes nuevas?    → VAE, GAN, Difusión (generativa) ← semana 14
                                   ⬇
   🎮 TU PROYECTO usa ②+③+④+⑤ en tiempo real para controlar un juego
```

### ① Una imagen es una tabla de números
Una foto de 640×480 son 640×480 cuadritos (**píxeles**). Cada píxel tiene 3 números: cuánto **rojo, verde y azul** (RGB) tiene, de 0 a 255.
⚠️ Detalle que sale en tu código: **OpenCV** guarda los colores al revés (**BGR**), y **MediaPipe** los quiere en **RGB**. Por eso el código hace `cv2.cvtColor(..., cv2.COLOR_BGR2RGB)`.

### ② CNN: "¿qué hay en la foto?" (clasificación)
Una **red neuronal** es como un niño que aprende viendo muchos ejemplos y corrigiéndose.
Una **CNN** (red convolucional) es una red especial para imágenes: pasa **"lupas" (filtros)** por la foto.
- Primeras lupas: rayitas y bordes → luego formas → al final objetos completos.
- Salida: **una etiqueta + una confianza**. Ej.: "gato, 93 %".
👉 Es lo que hiciste en la PC3 con los logos dibujados.

### ③ Detección: "¿qué hay y DÓNDE?"
Ya no basta decir "hay un perro": hay que **dibujarle una caja** alrededor.
- **Faster R-CNN** (2 pasos): primero propone "aquí podría haber algo", luego clasifica cada propuesta. **Preciso pero lento.**
- **YOLO** = *You Only Look Once* (1 paso): mira la imagen **una sola vez** y saca todas las cajas de golpe. **Rapidísimo → sirve para video en vivo.** Por eso lo vieron con la cámara en Colab.

### ④ Segmentación semántica: "¿de quién es cada píxel?"
En vez de una caja, se **pinta cada píxel**: este píxel es persona, este es fondo… (Detectron2 en la semana 12).
👉 En tu juego, el **Selfie Segmenter** pinta tu silueta y la ponemos como un **holograma azul** detrás de los meteoros.

### ⑤ Landmarks (puntos clave): "¿dónde están las articulaciones?"
Después de encontrar la mano (o la cara), otra red ubica **puntos específicos**. Para la mano son **21 puntos**: la muñeca (0), cada nudillo y cada punta de dedo (4, 8, 12, 16, 20).
**MediaPipe** es una caja de herramientas de Google con modelos **ya entrenados** para esto: cara, manos, cuerpo, segmentación… y corren rápido incluso **sin tarjeta de video**.

### ⑥ IA generativa (lo último que vieron: "encodear y decodear")
Aquí la IA ya no reconoce: **crea**.
- **VAE (autoencoder variacional):** un **encoder** comprime la imagen a pocos números (el **espacio latente**) y un **decoder** la reconstruye. Si caminas entre dos puntos del espacio latente obtienes una mezcla suave: eso es la **interpolación latente** (14.0).
- **GAN:** dos redes que compiten: un **falsificador** (generador) crea imágenes y un **detective** (discriminador) intenta descubrir si son falsas. Así ambos mejoran. **SRGAN** usa esto para **aumentar la resolución** (14.8, 14.9).
- **Difusión:** aprende a **quitar ruido** poco a poco hasta que aparece una imagen (como Stable Diffusion).
👉 Tu juego **no** usa generativa (no hace falta), pero en el informe aparece como **trabajo futuro** (generar los meteoros con una GAN). Si el profe pregunta, ya sabes qué decir.

---

## 3. Tu proyecto: **Escudo de Gestos** 🛡️✋

### La idea en una frase
> Defiende la ciudad de una lluvia de meteoros durante **5 minutos** usando **solo tu mano**: la **posición** de la mano apunta el cañón y el **gesto** elige el color del disparo.

| Gesto | Color del meteoro que destruye |
|---|---|
| ✊ Puño | 🔴 rojo |
| ✋ Palma abierta | 🔵 azul |
| ✌️ Victoria | 🟢 verde |
| 👍 Pulgar arriba | 🟡 amarillo |

- Gesto correcto → 💥 meteoro destruido, sumas puntos y **combo** (cada 5 seguidos, el multiplicador sube hasta x5).
- Gesto equivocado → el disparo **rebota** y pierdes el combo.
- Meteoro toca el suelo → el **escudo** pierde energía. Si llega a 0 → −500 puntos y se recarga (**la partida siempre dura los 5 minutos completos**).

**4 fases** (la dificultad sube sola):

| Tiempo | Fase | Qué cambia |
|---|---|---|
| 0:00–1:00 | Calentamiento | Solo puño y palma, lento |
| 1:00–2:30 | Lluvia | + Victoria |
| 2:30–4:00 | Tormenta | + Pulgar, meteoros en diagonal |
| 4:00–5:00 | Asalto final | Todo rápido, **puntos x2** |

Al final: **rango S / A / B / C**, precisión del gesto, mejor combo y **récord** (para retar al compañero externo).

### ¿Por qué es un buen proyecto para ESTE curso?
Porque es la misma pregunta que YOLO (**¿qué? y ¿dónde?**) pero aplicada a la mano:
- **¿Dónde está la mano?** → detección + landmarks → mueve el cañón.
- **¿Qué gesto hace?** → clasificación (CNN) → color del disparo.
- **Bonus:** segmentación → tu silueta como holograma.

### Lo que pasa en UN fotograma (≈ 1/30 de segundo)
Mira `capturas/0_diagrama_flujo.png`.

1. 📷 **Webcam** (`vision/camera.py`): un hilo aparte saca fotos sin parar y guarda solo la más reciente. (Si la IA se demora, no se acumula retraso.)
2. 🪞 **Espejo + BGR→RGB** (`vision/source.py`): volteamos la imagen para que tu derecha sea la derecha del juego.
3. 🧠 **Gesture Recognizer de MediaPipe** (`vision/tracker.py`), que por dentro tiene 3 redes:
   1. **Detector de palma** (de la familia de YOLO/SSD): encuentra la mano.
   2. **Landmarks**: ubica los 21 puntos.
   3. **Clasificador**: dice el gesto + confianza. Ej.: `"Closed_Fist", 0.93`.
4. 🧽 **Filtro anti-temblor** (`core/gestures.py`):
   - Si la confianza es < 0,55 → se ignora.
   - Para **cambiar** de arma, el gesto debe repetirse **3 fotogramas seguidos** (evita parpadeos).
   - Para **dejar** de disparar, debe faltar **8 fotogramas**.
5. 🎯 **Apuntar** (`core/geometry.py`): se usa el punto 9 (centro de la mano). Solo se usa el **70 % central** del encuadre, así no tienes que sacar la mano del cuadro para llegar a los bordes.
6. 👤 **Selfie Segmenter** (cada 2 fotogramas para ahorrar CPU): la máscara de tu silueta → holograma.
7. 🎮 **Juego** (`game.py`): mover el cañón, disparar, revisar choques, puntaje, fases, dibujar.

---

## 4. Mapa del código (para "exponer el código")

| Si te preguntan por… | Abre este archivo | Qué mostrar |
|---|---|---|
| Cómo se usa MediaPipe | `vision/tracker.py` | `GestureRecognizerOptions`, `RunningMode.VIDEO`, `recognize_for_video`, landmark 9 |
| Segmentación | `vision/tracker.py` + `ui/vision_view.py` | `ImageSegmenter`, `confidence_masks`, `hologram_surface` |
| Cómo se evita el temblor | `core/gestures.py` | `stabilize()` y las constantes `FRAMES_TO_SWITCH`, `MIN_GESTURE_SCORE` |
| Las fases de 5 minutos | `core/phases.py` | tabla `PHASES` |
| Puntaje y combos | `core/scoring.py` | `register_hit`, `combo_multiplier`, `RANKS` |
| El bucle del juego | `game.py` | `run()` → leer visión → eventos → actualizar → dibujar |
| Choques | `game.py` | `_resolve_collisions()` (mismo color = destruye, otro color = rebota) |
| Por qué no se congela | `vision/camera.py` | hilo + `Lock` + "solo el último fotograma" |
| Que funciona | `tests/` | `python -m pytest -q` → **37 passed** |

**Diferencias con la Demo Cohetes** (por si preguntan "¿no es lo mismo que la demo?"):

| Demo Cohetes | Escudo de Gestos |
|---|---|
| Cara (Face Landmarker) | **Mano** (Gesture Recognizer) + **segmentación** |
| 1 dato: ángulo de la cabeza | 2 datos: **posición** + **gesto (clasificación)** |
| Si te tocan, termina | **Siempre dura 5 min**, 4 fases, combos, rangos, récord |
| Sin filtro | **Estabilizador temporal** + umbral de confianza |
| Sprites de imágenes | Todo dibujado con código |
| Sin pruebas | **37 pruebas automáticas** |

---

## 5. Cómo ejecutarlo

**Windows** (Python 3.12 de 64 bits). Abre PowerShell dentro de la carpeta `PC4_Nombre_Apellido`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**Linux (tu PC Fedora)**: tu `python3.12` del sistema está roto (falta `libpython3.12.so`), así que usa `uv`:

```bash
cd PC4_Nombre_Apellido
uv venv -p 3.12 .venv
VIRTUAL_ENV=.venv uv pip install -r requirements.txt
.venv/bin/python main.py
```

Opciones útiles:
- `--duracion 60` → ensayo de 1 minuto (las 4 fases se comprimen).
- `--sin-silueta` → si la laptop va lenta.
- `--sin-camara` → plan B: flechas + teclas 1-4.
- `--camara 1` → si tienes 2 cámaras.

---

## 6. La demostración en clase (con el compañero externo)

**Antes:**
- [ ] Probarlo **en la laptop que llevarás** (instalar todo en casa, no en clase).
- [ ] Ensayar con `--duracion 60`.
- [ ] Luz **de frente** (no una ventana detrás de ti).

**Durante:**
1. Abre `main.py` y deja el **menú** en pantalla.
2. Al compañero: *"Ponte a 60–80 cm. Mueve la mano para apuntar y haz el gesto del color del meteoro. Para empezar, muestra la palma."*
3. Señala el recuadro **"Lo que ve la IA"**: ahí se ve el esqueleto de su mano. Si se pone **rojo** ("¡No veo tu mano!"), que vuelva a ponerla en el cuadro.
4. Mientras juega, explica: *"Arriba a la derecha está la detección de landmarks; el fondo azul es su silueta, eso es segmentación semántica."*
5. Al final muestra el **rango** y el **récord**.

**Plan B:** si la cámara falla, `--sin-camara` (y lo explicas igual).

---

## 7. Lo que TÚ tienes que completar ✍️

- [ ] Renombrar el ZIP: `PC4_TuNombre_TuApellido.zip` (y la carpeta de adentro, si quieres).
- [ ] En el **informe**: universidad, curso, docente, nombres y códigos de la carátula.
- [ ] En Word: clic derecho en el **Índice → Actualizar campos** (o aceptar cuando Word lo pregunte al abrir).
- [ ] Reemplazar las capturas por **capturas tuyas jugando** (las actuales usan una foto de prueba oficial de MediaPipe).
- [ ] En la sección 6.3: anotar los **puntajes reales** del equipo y del compañero externo.
- [ ] Repartir el `SPEECH_Exposicion.txt` entre los integrantes.

---

## 8. Preguntas que podría hacer el profe 🎤

**¿Por qué MediaPipe y no YOLO?**
YOLO da una **caja**; MediaPipe da **21 puntos + el gesto**, ya entrenado con miles de manos y corre en **CPU** (~30 ms por fotograma). Además, el enunciado pide MediaPipe.

**¿Qué hay "dentro" de MediaPipe Hands?**
Un **detector de palma** de una sola pasada (familia SSD/YOLO) → recorte → red de **landmarks** (21 puntos) → **clasificador** de gestos (red neuronal).

**¿Qué es el modo VIDEO?**
MediaPipe recuerda dónde estaba la mano en el fotograma anterior y la **rastrea** en vez de buscarla de cero cada vez. Por eso pide marcas de tiempo crecientes (`timestamp_ms`).

**¿Por qué el estabilizador?**
El modelo a veces duda un fotograma (puño ↔ pulgar). Pedir 3 fotogramas iguales (~0,1 s) elimina ese parpadeo sin que el jugador sienta retraso.

**¿Por qué se voltea la imagen?**
Para que funcione como un espejo: si mueves la mano a tu derecha, el cañón va a la derecha.

**¿Qué pasa si la IA se demora?**
La cámara corre en otro **hilo** y solo se procesa el fotograma más nuevo: no se acumula retraso.

**¿Cómo garantizan los 5 minutos?**
El reloj solo avanza mientras se juega (la pausa lo detiene) y al romperse el escudo no hay *game over*: hay penalización.

**¿Cómo probaron el juego sin jugar 100 veces?**
Con **pytest**: 37 pruebas, incluida una partida completa simulada con una "mano virtual". También simulamos jugadores automáticos (experto, bueno, novato) para calibrar los rangos.

---

## 9. Mini-glosario

| Palabra | En simple |
|---|---|
| Píxel | Cuadrito de color de la imagen |
| Fotograma (frame) | Una foto de las ~30 por segundo de la cámara |
| CNN | Red neuronal con "lupas" para imágenes |
| Clasificación | Decir **qué** es |
| Detección | Decir **qué** es y **dónde** (caja) |
| Segmentación | Decir de qué clase es **cada píxel** |
| Landmark | Punto clave (nudillo, punta del dedo…) |
| Score / confianza | Qué tan segura está la IA (0 a 1) |
| Modelo preentrenado | Red que otro ya entrenó; tú solo la usas |
| Hilo (thread) | Tarea que corre en paralelo |
| Encoder / decoder | Comprimir / reconstruir (VAE) |
| Espacio latente | La versión comprimida en números de una imagen |
| GAN | Falsificador vs. detective |
