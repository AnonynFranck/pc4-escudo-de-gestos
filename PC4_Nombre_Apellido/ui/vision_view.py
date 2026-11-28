"""Lo que "ve" la IA: vista previa con esqueleto de la mano y holograma por segmentación."""
from typing import Optional

import cv2
import numpy as np
import pygame

from vision.tracker import HandReading

PREVIEW_SIZE = (192, 144)
HOLO_GRID = (160, 120)  # resolución baja: suficiente para una silueta y muy rápida
HOLO_ALPHA = 60

# Pares de landmarks que forman los "huesos" de la mano (21 puntos de MediaPipe)
HAND_CONNECTIONS = (
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
)


def _to_surface(rgb: np.ndarray) -> pygame.Surface:
    height, width = rgb.shape[:2]
    return pygame.image.frombuffer(np.ascontiguousarray(rgb).tobytes(), (width, height), "RGB")


def preview_surface(rgb: np.ndarray, hand: Optional[HandReading], color) -> pygame.Surface:
    """Miniatura de la cámara con el esqueleto de la mano dibujado encima."""
    small = cv2.resize(rgb, PREVIEW_SIZE, interpolation=cv2.INTER_AREA)  # copia nueva
    if hand is not None:
        w, h = PREVIEW_SIZE
        pts = [(int(x * w), int(y * h)) for x, y in hand.landmarks]
        for a, b in HAND_CONNECTIONS:
            cv2.line(small, pts[a], pts[b], color, 2)
        for point in pts:
            cv2.circle(small, point, 3, (255, 255, 255), -1)
    return _to_surface(small)


def hologram_surface(mask: np.ndarray, color, target_size) -> pygame.Surface:
    """Convierte la máscara de segmentación (persona = 1) en una silueta translúcida."""
    small = cv2.resize(mask.astype(np.float32), HOLO_GRID, interpolation=cv2.INTER_LINEAR)
    rgba = np.zeros((HOLO_GRID[1], HOLO_GRID[0], 4), dtype=np.uint8)
    rgba[..., :3] = color
    rgba[..., 3] = (np.clip(small, 0.0, 1.0) * HOLO_ALPHA).astype(np.uint8)
    surf = pygame.image.frombuffer(rgba.tobytes(), HOLO_GRID, "RGBA")
    return pygame.transform.smoothscale(surf, target_size)
