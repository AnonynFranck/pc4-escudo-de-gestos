"""Íconos de mano dibujados con primitivas de pygame (sin imágenes externas)."""
import pygame

OUTLINE = (20, 22, 40)


def _finger(surface: pygame.Surface, color, start, end, width: int) -> None:
    pygame.draw.line(surface, color, start, end, width)
    for point in (start, end):
        pygame.draw.circle(surface, color, point, width // 2)


def _palm(surface, color, center, w, h, u) -> None:
    rect = pygame.Rect(0, 0, w, h)
    rect.center = center
    pygame.draw.rect(surface, color, rect, border_radius=int(u * 1.4))


def _open_palm(surface, color, cx, cy, u, fw) -> None:
    for dx, top in ((-1.8, -4.4), (-0.6, -5.0), (0.6, -4.6), (1.8, -3.6)):
        _finger(surface, color, (cx + dx * u, cy), (cx + dx * u, cy + top * u), fw)
    _finger(surface, color, (cx - 2.0 * u, cy + 1.6 * u), (cx - 3.9 * u, cy - 0.6 * u), fw)
    _palm(surface, color, (cx, cy + 1.6 * u), 5 * u, 4.4 * u, u)


def _fist(surface, color, cx, cy, u, fw) -> None:
    _palm(surface, color, (cx, cy + 0.8 * u), 5.4 * u, 5.4 * u, u)
    for dx in (-1.9, -0.65, 0.65, 1.9):
        pygame.draw.circle(surface, color, (cx + dx * u, cy - 1.8 * u), fw * 0.62)
        pygame.draw.line(surface, OUTLINE, (cx + dx * u + 0.6 * u, cy - 1.6 * u),
                         (cx + dx * u + 0.6 * u, cy - 0.2 * u), max(1, int(u * 0.3)))
    pygame.draw.line(surface, OUTLINE, (cx - 2.4 * u, cy + 0.9 * u), (cx + 0.6 * u, cy + 0.6 * u),
                     max(2, int(u * 0.45)))


def _victory(surface, color, cx, cy, u, fw) -> None:
    _finger(surface, color, (cx - 0.8 * u, cy), (cx - 2.5 * u, cy - 4.8 * u), fw)
    _finger(surface, color, (cx + 0.7 * u, cy), (cx + 2.2 * u, cy - 4.8 * u), fw)
    _palm(surface, color, (cx, cy + 1.6 * u), 5 * u, 4.4 * u, u)
    for dx in (1.0, 2.1):
        pygame.draw.circle(surface, OUTLINE, (cx + dx * u, cy + 0.2 * u), max(1, int(u * 0.35)))


def _thumb_up(surface, color, cx, cy, u, fw) -> None:
    _finger(surface, color, (cx - 1.4 * u, cy + 0.5 * u), (cx - 1.4 * u, cy - 4.6 * u), int(fw * 1.15))
    _palm(surface, color, (cx + 0.6 * u, cy + 1.8 * u), 5 * u, 4.2 * u, u)
    for dy in (0.4, 1.5, 2.6):
        pygame.draw.line(surface, OUTLINE, (cx - 0.6 * u, cy + dy * u), (cx + 2.8 * u, cy + dy * u),
                         max(1, int(u * 0.3)))


_DRAWERS = {"hielo": _open_palm, "fuego": _fist, "planta": _victory, "rayo": _thumb_up}


def draw_gesture_icon(surface: pygame.Surface, weapon_key: str, center, size: float, color) -> None:
    """Dibuja el gesto `weapon_key` centrado en `center`; `size` es el alto aproximado."""
    u = size / 10
    cx, cy = center[0], center[1] + 0.2 * u
    _DRAWERS[weapon_key](surface, color, cx, cy, u, max(2, int(u * 1.25)))
