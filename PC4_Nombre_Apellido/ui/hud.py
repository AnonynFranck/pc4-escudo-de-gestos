"""HUD durante la partida: tiempo, puntaje, escudo, leyenda de gestos y suelo."""
import math

import pygame

from config import (COLOR_DANGER, COLOR_MUTED, COLOR_SHIELD, COLOR_TEXT, GROUND_Y, SCREEN_HEIGHT,
                    SCREEN_WIDTH, SHIELD_MAX)
from core.gestures import WEAPONS
from core.phases import Phase
from core.scoring import Score, combo_multiplier
from ui.fonts import text
from ui.icons import draw_gesture_icon

PANEL = (16, 20, 44, 200)
LEGEND_CELL = 132
PLAY_PREVIEW_POS = (SCREEN_WIDTH - 202, 88)
MENU_PREVIEW_POS = (SCREEN_WIDTH - 232, 404)


def _panel(screen: pygame.Surface, rect: pygame.Rect) -> None:
    surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(surf, PANEL, surf.get_rect(), border_radius=12)
    screen.blit(surf, rect)


def format_time(seconds: float) -> str:
    seconds = max(0, math.ceil(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def draw_ground(screen: pygame.Surface, shield: float, time_s: float) -> None:
    """Ciudad en el suelo protegida por un escudo cuya intensidad depende de la energía."""
    pygame.draw.rect(screen, (14, 16, 34), (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y))
    for i, x in enumerate(range(0, SCREEN_WIDTH, 48)):
        h = 10 + (i * 37) % 22
        pygame.draw.rect(screen, (30, 34, 64), (x + 4, GROUND_Y + 30 - h, 38, h + 10))
    ratio = shield / SHIELD_MAX
    pulse = 0.75 + 0.25 * math.sin(time_s * 6)
    color = COLOR_SHIELD if ratio > 0.3 else COLOR_DANGER
    glow = pygame.Surface((SCREEN_WIDTH, 14), pygame.SRCALPHA)
    glow.fill((*color, int(40 + 140 * ratio * pulse)))
    screen.blit(glow, (0, GROUND_Y - 7))
    pygame.draw.line(screen, color, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 2)


def draw_top_bar(screen, remaining_s: float, phase: Phase, score: Score, shield: float, best: int) -> None:
    # Tiempo (centro): el dato más importante, el más grande
    _panel(screen, pygame.Rect(SCREEN_WIDTH // 2 - 120, 8, 240, 70))
    urgent = remaining_s <= 30
    text(screen, format_time(remaining_s), 40, COLOR_DANGER if urgent else COLOR_TEXT,
         (SCREEN_WIDTH // 2, 10), "midtop", bold=True)
    text(screen, phase.title, 15, COLOR_MUTED, (SCREEN_WIDTH // 2, 56), "midtop")

    # Puntaje y combo (izquierda)
    _panel(screen, pygame.Rect(10, 8, 230, 70))
    text(screen, f"{score.points:,}".replace(",", " "), 32, COLOR_TEXT, (24, 10), bold=True)
    mult = combo_multiplier(score.combo)
    combo_color = (255, 215, 64) if mult > 1 else COLOR_MUTED
    text(screen, f"combo {score.combo}  ·  x{mult}   récord {best}", 15, combo_color, (24, 52))

    # Escudo (derecha)
    _panel(screen, pygame.Rect(SCREEN_WIDTH - 240, 8, 230, 70))
    text(screen, "ESCUDO", 15, COLOR_MUTED, (SCREEN_WIDTH - 226, 14))
    bar = pygame.Rect(SCREEN_WIDTH - 226, 40, 200, 18)
    pygame.draw.rect(screen, (40, 44, 70), bar, border_radius=9)
    fill = bar.copy()
    fill.width = int(bar.width * shield / SHIELD_MAX)
    pygame.draw.rect(screen, COLOR_SHIELD if shield > 30 else COLOR_DANGER, fill, border_radius=9)
    text(screen, f"{int(shield)}%", 15, COLOR_TEXT, (SCREEN_WIDTH - 24, 14), "topright")


def draw_legend(screen: pygame.Surface, weapon_count: int, active_key) -> None:
    """Recordatorio de qué gesto destruye qué color (solo los de la fase actual)."""
    weapons = WEAPONS[:weapon_count]
    width = 20 + LEGEND_CELL * len(weapons)
    _panel(screen, pygame.Rect(10, GROUND_Y - 78, width, 66))
    for i, weapon in enumerate(weapons):
        x = 24 + i * LEGEND_CELL
        is_active = weapon.key == active_key
        if is_active:
            pygame.draw.rect(screen, weapon.color, (x - 6, GROUND_Y - 74, LEGEND_CELL - 8, 58), 2, border_radius=10)
        pygame.draw.circle(screen, weapon.color, (x + 18, GROUND_Y - 45), 20)
        draw_gesture_icon(screen, weapon.key, (x + 18, GROUND_Y - 45), 26, (250, 250, 255))
        text(screen, weapon.label, 14, COLOR_TEXT if is_active else COLOR_MUTED,
             (x + 44, GROUND_Y - 45), "midleft", bold=is_active)


def draw_preview(screen: pygame.Surface, preview, status: str, hand_lost: bool, topleft) -> None:
    rect = pygame.Rect(topleft, (192, 144))
    if preview is not None:
        screen.blit(preview, rect)
        pygame.draw.rect(screen, COLOR_DANGER if hand_lost else COLOR_SHIELD, rect, 2, border_radius=4)
        caption = "¡No veo tu mano!" if hand_lost else "Lo que ve la IA"
        text(screen, caption, 14, COLOR_DANGER if hand_lost else COLOR_MUTED, (rect.centerx, rect.bottom + 4),
             "midtop", bold=hand_lost)
    elif status:
        _panel(screen, rect)
        for i, line in enumerate(_wrap(status, 24)):
            text(screen, line, 14, COLOR_MUTED, (rect.x + 10, rect.y + 10 + i * 18))


def _wrap(message: str, width: int) -> list:
    lines, current = [], ""
    for word in message.split():
        if len(current) + len(word) + 1 > width and current:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    return lines + [current] if current else lines
