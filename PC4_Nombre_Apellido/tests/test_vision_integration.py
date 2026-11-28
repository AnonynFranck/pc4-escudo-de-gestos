"""Integración con los modelos reales de MediaPipe (sin cámara)."""
import numpy as np

from vision.source import NoVision
from vision.tracker import VisionTracker


def test_real_models_load_and_return_no_hand_on_black_image():
    black = np.zeros((480, 640, 3), dtype=np.uint8)
    with VisionTracker(use_segmentation=True, segment_every=1) as tracker:
        first = tracker.process(black, 10)
        second = tracker.process(black, 10)  # marca de tiempo repetida: debe corregirse sola
    assert first.hand is None and second.hand is None
    assert first.mask is not None and first.mask.shape == (480, 640)
    assert float(first.mask.max()) < 0.5  # no hay persona en una imagen negra


def test_no_vision_fallback_is_harmless():
    source = NoVision("sin cámara")
    assert source.poll() is None
    source.close()
