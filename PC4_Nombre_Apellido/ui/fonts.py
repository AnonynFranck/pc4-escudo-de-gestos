"""Fuentes con caché. Usa Segoe UI (Windows) o DejaVu Sans (Linux) si existen."""
from functools import lru_cache

import pygame

_FAMILIES = ["segoeui", "dejavusans", "helvetica", "arial"]


@lru_cache(maxsize=None)
def font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.SysFont(_FAMILIES, size, bold=bold)


def text(surface: pygame.Surface, message: str, size: int, color, pos, anchor: str = "topleft",
         bold: bool = False) -> pygame.Rect:
    """Dibuja `message` y devuelve su rectángulo. `anchor` es un atributo de pygame.Rect."""
    rendered = font(size, bold).render(message, True, color)
    rect = rendered.get_rect(**{anchor: pos})
    surface.blit(rendered, rect)
    return rect
