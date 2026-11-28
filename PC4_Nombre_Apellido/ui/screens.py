"""Pantallas completas: menú, pausa, anuncio de fase y resultados."""
import math

import pygame

from config import COLOR_MUTED, COLOR_SHIELD, COLOR_TEXT, SCREEN_HEIGHT, SCREEN_WIDTH
from core.gestures import WEAPONS
from core.phases import Phase
from core.scoring import Score, gesture_accuracy, rank_for
from ui.fonts import font, text
from ui.hud import format_time
from ui.icons import draw_gesture_icon

RANK_COLORS = {"S": (255, 215, 64), "A": (100, 230, 120), "B": (80, 180, 255), "C": (200, 200, 220)}


def _dim(screen: pygame.Surface, alpha: int = 170) -> None:
    veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    veil.fill((4, 6, 16, alpha))
    screen.blit(veil, (0, 0))


def draw_menu(screen: pygame.Surface, hold_ratio: float, duration_s: float, time_s: float) -> None:
    _dim(screen, 120)
    text(screen, "ESCUDO DE GESTOS", 64, COLOR_TEXT, (SCREEN_WIDTH // 2, 60), "midtop", bold=True)
    text(screen, f"Defiende la ciudad durante {format_time(duration_s)} usando solo tu mano",
         22, COLOR_MUTED, (SCREEN_WIDTH // 2, 140), "midtop")

    card_w, gap = 170, 22
    left = (SCREEN_WIDTH - (card_w * 4 + gap * 3)) // 2
    for i, weapon in enumerate(WEAPONS):
        rect = pygame.Rect(left + i * (card_w + gap), 200, card_w, 190)
        bob = math.sin(time_s * 2 + i) * 4
        pygame.draw.rect(screen, (20, 24, 52), rect, border_radius=16)
        pygame.draw.rect(screen, weapon.color, rect, 2, border_radius=16)
        pygame.draw.circle(screen, weapon.color, (rect.centerx, rect.y + 72 + bob), 46)
        draw_gesture_icon(screen, weapon.key, (rect.centerx, rect.y + 72 + bob), 60, (250, 250, 255))
        text(screen, weapon.label, 22, COLOR_TEXT, (rect.centerx, rect.y + 132), "midtop", bold=True)
        text(screen, f"tecla {weapon.hotkey}", 14, COLOR_MUTED, (rect.centerx, rect.y + 162), "midtop")

    lines = (
        "Mueve la mano a izquierda y derecha para apuntar el cañón.",
        "Haz el gesto del MISMO COLOR que el meteoro para destruirlo.",
        "El gesto equivocado rebota. Si el meteoro toca el suelo, el escudo se daña.",
    )
    for i, line in enumerate(lines):
        text(screen, line, 17, COLOR_TEXT, (60, 418 + i * 28))

    center = (84, 536)
    pygame.draw.circle(screen, (40, 44, 70), center, 24, 5)
    if hold_ratio > 0:
        arc = pygame.Rect(0, 0, 48, 48)
        arc.center = center
        pygame.draw.arc(screen, COLOR_SHIELD, arc, math.pi / 2, math.pi / 2 + math.tau * hold_ratio, 5)
    text(screen, "Mantén la PALMA abierta o presiona ENTER", 21, COLOR_SHIELD,
         (center[0] + 40, center[1]), "midleft", bold=True)


def draw_phase_banner(screen: pygame.Surface, phase: Phase, progress: float) -> None:
    """Anuncio de nueva fase; `progress` va de 0 a 1 mientras se muestra."""
    alpha = int(255 * min(1.0, 4 * min(progress, 1 - progress)))
    band = pygame.Surface((SCREEN_WIDTH, 110), pygame.SRCALPHA)
    band.fill((10, 14, 36, int(alpha * 0.8)))
    screen.blit(band, (0, SCREEN_HEIGHT // 2 - 80))
    title = font(44, True).render(phase.title, True, COLOR_TEXT)
    title.set_alpha(alpha)
    screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 45)))
    hint = font(22).render(phase.hint, True, COLOR_SHIELD)
    hint.set_alpha(alpha)
    screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 5)))


def draw_pause(screen: pygame.Surface) -> None:
    _dim(screen)
    text(screen, "PAUSA", 60, COLOR_TEXT, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40), "center", bold=True)
    text(screen, "P para continuar · ESC para salir", 20, COLOR_MUTED,
         (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20), "center")


def draw_results(screen: pygame.Surface, score: Score, best: int, is_record: bool) -> None:
    _dim(screen, 200)
    rank = rank_for(score.points)
    text(screen, "¡MISIÓN CUMPLIDA!", 46, COLOR_TEXT, (SCREEN_WIDTH // 2, 50), "midtop", bold=True)
    text(screen, rank, 150, RANK_COLORS[rank], (SCREEN_WIDTH // 2 - 200, 300), "center", bold=True)
    text(screen, "RANGO", 18, COLOR_MUTED, (SCREEN_WIDTH // 2 - 200, 390), "center")

    stats = (
        ("Puntaje", f"{score.points}"),
        ("Meteoros destruidos", f"{score.hits}"),
        ("Precisión del gesto", f"{gesture_accuracy(score):.0f}%"),
        ("Mejor combo", f"{score.best_combo}"),
        ("Meteoros que tocaron el suelo", f"{score.ground_impacts}"),
        ("Escudos rotos", f"{score.shields_broken}"),
    )
    for i, (label, value) in enumerate(stats):
        y = 170 + i * 42
        text(screen, label, 20, COLOR_MUTED, (SCREEN_WIDTH // 2 - 40, y))
        text(screen, value, 24, COLOR_TEXT, (SCREEN_WIDTH // 2 + 360, y - 2), "topright", bold=True)

    record = "¡NUEVO RÉCORD!" if is_record else f"Récord a superar: {best}"
    text(screen, record, 26, (255, 215, 64) if is_record else COLOR_MUTED,
         (SCREEN_WIDTH // 2, 470), "midtop", bold=is_record)
    text(screen, "ENTER o PALMA para jugar otra vez · ESC para salir", 20, COLOR_SHIELD,
         (SCREEN_WIDTH // 2, 540), "midtop")

