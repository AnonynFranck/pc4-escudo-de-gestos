"""Fuente de visión que consume el juego: cámara real o "sin cámara"."""
import logging
from contextlib import ExitStack
from typing import Optional, Protocol

import cv2

from vision.camera import Webcam
from vision.tracker import VisionFrame, VisionTracker

log = logging.getLogger(__name__)


class VisionSource(Protocol):
    status: str

    def poll(self) -> Optional[VisionFrame]: ...

    def close(self) -> None: ...


class NoVision:
    """Se usa si no hay cámara o faltan modelos: el juego sigue con teclado."""

    def __init__(self, reason: str) -> None:
        self.status = reason

    def poll(self) -> Optional[VisionFrame]:
        return None

    def close(self) -> None:
        pass


class CameraVision:
    def __init__(self, camera_index: int = 0, use_segmentation: bool = True) -> None:
        self.status = "Abriendo cámara..."
        self._stack = ExitStack()
        self._tracker = self._stack.enter_context(VisionTracker(use_segmentation))
        self._webcam = Webcam(camera_index)
        self._webcam.start()
        self._stack.callback(self._webcam.stop)

    def poll(self) -> Optional[VisionFrame]:
        sample = self._webcam.read()
        if sample is None:
            if self._webcam.finished.is_set():
                self.status = "Cámara no disponible: juega con flechas y teclas 1-4."
            return None
        timestamp_ms, frame = sample
        rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
        self.status = ""
        return self._tracker.process(rgb, timestamp_ms)

    def close(self) -> None:
        self._stack.close()


def open_vision(camera_index: int, use_segmentation: bool) -> VisionSource:
    try:
        return CameraVision(camera_index, use_segmentation)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        log.error("No se pudo iniciar MediaPipe: %s", error)
        return NoVision(f"Visión desactivada ({error}). Usa el teclado.")
