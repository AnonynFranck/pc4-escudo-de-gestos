"""Captura de la webcam en un hilo aparte para no congelar el juego.

El hilo solo guarda el fotograma más reciente; el juego lo toma cuando puede.
Si la IA tarda, se descartan fotogramas viejos en vez de acumular retraso.
"""
import logging
from threading import Event, Lock, Thread
from time import monotonic_ns
from typing import Optional, Tuple

import cv2
import numpy as np

from config import CAMERA_HEIGHT, CAMERA_WIDTH

log = logging.getLogger(__name__)

Sample = Tuple[int, np.ndarray]  # (tiempo en ms, imagen BGR)


class Webcam:
    def __init__(self, index: int = 0) -> None:
        self.index = index
        self.finished = Event()
        self._stop = Event()
        self._lock = Lock()
        self._latest: Optional[Sample] = None
        self._thread = Thread(target=self._capture, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def _capture(self) -> None:
        stream = None
        try:
            stream = cv2.VideoCapture(self.index)
            stream.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
            stream.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
            if not stream.isOpened():
                log.warning("No se pudo abrir la cámara %s", self.index)
            while stream.isOpened() and not self._stop.is_set():
                ok, frame = stream.read()
                if not ok:
                    log.warning("La cámara dejó de enviar imágenes")
                    break
                with self._lock:
                    self._latest = (monotonic_ns() // 1_000_000, frame)
        except cv2.error as error:
            log.error("Error de OpenCV al usar la cámara: %s", error)
        finally:
            if stream is not None:
                stream.release()
            self.finished.set()

    def read(self) -> Optional[Sample]:
        """Devuelve el último fotograma nuevo (una sola vez) o None."""
        with self._lock:
            latest, self._latest = self._latest, None
        return latest

    def stop(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2)
