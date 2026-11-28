"""Los dos modelos de MediaPipe que usa el juego.

1. Gesture Recognizer: detecta la mano (detector de palma, parecido a YOLO/SSD),
   ubica 21 puntos clave (landmarks) y clasifica el gesto con una red neuronal.
2. Selfie Segmenter: segmentación semántica persona/fondo; con ella dibujamos
   la silueta del jugador como un holograma detrás del juego.
"""
from dataclasses import dataclass
from typing import Optional, Tuple

import mediapipe as mp
import numpy as np

from config import GESTURE_MODEL, SEGMENTER_MODEL

PALM_CENTER = 9  # landmark de la base del dedo medio: centro estable de la mano

Point = Tuple[float, float]


@dataclass(frozen=True)
class HandReading:
    x: float  # 0..1, ya en vista espejo
    y: float
    gesture: Optional[str]  # categoría de MediaPipe, p. ej. "Open_Palm"
    score: float
    landmarks: Tuple[Point, ...]  # 21 puntos normalizados


@dataclass(frozen=True)
class VisionFrame:
    rgb: np.ndarray  # imagen espejo en RGB (para la vista previa)
    hand: Optional[HandReading]
    mask: Optional[np.ndarray]  # probabilidad de "persona" por píxel (0..1)


def _read_model(path) -> bytes:
    if not path.exists():
        raise FileNotFoundError(f"Falta el modelo {path.name} en la carpeta models/")
    return path.read_bytes()


def _first_hand(result) -> Optional[HandReading]:
    if not result.hand_landmarks:
        return None
    points = tuple((p.x, p.y) for p in result.hand_landmarks[0])
    gesture, score = None, 0.0
    if result.gestures and result.gestures[0]:
        top = result.gestures[0][0]
        gesture, score = top.category_name, float(top.score)
    cx, cy = points[PALM_CENTER]
    return HandReading(x=cx, y=cy, gesture=gesture, score=score, landmarks=points)


class VisionTracker:
    """Envuelve los modelos de MediaPipe. Úsalo con `with VisionTracker() as t:`."""

    def __init__(self, use_segmentation: bool = True, segment_every: int = 2) -> None:
        self.use_segmentation = use_segmentation
        self.segment_every = max(1, segment_every)
        self._frame_count = 0
        self._last_mask: Optional[np.ndarray] = None
        self._last_ts = -1
        self._recognizer = None
        self._segmenter = None

    def __enter__(self) -> "VisionTracker":
        vision = mp.tasks.vision
        self._recognizer = vision.GestureRecognizer.create_from_options(
            vision.GestureRecognizerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_buffer=_read_model(GESTURE_MODEL)),
                running_mode=vision.RunningMode.VIDEO,
                num_hands=1,
                min_hand_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
        )
        if self.use_segmentation and SEGMENTER_MODEL.exists():
            self._segmenter = vision.ImageSegmenter.create_from_options(
                vision.ImageSegmenterOptions(
                    base_options=mp.tasks.BaseOptions(model_asset_buffer=_read_model(SEGMENTER_MODEL)),
                    running_mode=vision.RunningMode.VIDEO,
                    output_confidence_masks=True,
                    output_category_mask=False,
                )
            )
        return self

    def __exit__(self, *exc) -> None:
        for model in (self._recognizer, self._segmenter):
            if model is not None:
                model.close()

    def process(self, rgb: np.ndarray, timestamp_ms: int) -> VisionFrame:
        """Analiza un fotograma RGB ya volteado en espejo."""
        # MediaPipe en modo VIDEO exige marcas de tiempo estrictamente crecientes.
        timestamp_ms = max(timestamp_ms, self._last_ts + 1)
        self._last_ts = timestamp_ms
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        hand = _first_hand(self._recognizer.recognize_for_video(image, timestamp_ms))

        self._frame_count += 1
        if self._segmenter is not None and self._frame_count % self.segment_every == 0:
            result = self._segmenter.segment_for_video(image, timestamp_ms)
            if result.confidence_masks:
                # El modelo selfie devuelve la probabilidad de "persona" (índice 0).
                self._last_mask = np.squeeze(result.confidence_masks[0].numpy_view()).copy()
        return VisionFrame(rgb=rgb, hand=hand, mask=self._last_mask)
