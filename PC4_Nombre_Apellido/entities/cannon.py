"""Cañón del jugador: sigue la mano en X y dispara con el color del gesto activo."""
from typing import Optional

import pygame

from config import CANNON_Y, FIRE_INTERVAL_MS, SCREEN_WIDTH
from core.geometry import clamp, smooth
from core.gestures import Weapon
from entities.projectile import Projectile
from ui.icons import draw_gesture_icon

FOLLOW_FACTOR_PER_FRAME = 0.35  # suavizado para que el temblor de la mano no se note
KEYBOARD_SPEED = 620.0  # px/s con flechas
IDLE_COLOR = (110, 115, 140)
METAL = (48, 54, 82)
HALF_WIDTH = 34


class Cannon:
    def __init__(self) -> None:
        self.x = SCREEN_WIDTH / 2
        self.target_x = self.x
        self.weapon: Optional[Weapon] = None
        self._cooldown_ms = 0.0

    def aim_at(self, screen_x: float) -> None:
        self.target_x = clamp(screen_x, HALF_WIDTH, SCREEN_WIDTH - HALF_WIDTH)

    def nudge(self, direction: int, dt_s: float) -> None:
        self.aim_at(self.target_x + direction * KEYBOARD_SPEED * dt_s)

    def update(self, dt_s: float) -> Optional[Projectile]:
        """Mueve el cañón y devuelve un disparo nuevo si corresponde."""
        self.x = smooth(self.x, self.target_x, FOLLOW_FACTOR_PER_FRAME * dt_s * 60)
        self._cooldown_ms = max(0.0, self._cooldown_ms - dt_s * 1000)
        if self.weapon is None or self._cooldown_ms > 0:
            return None
        self._cooldown_ms = FIRE_INTERVAL_MS
        return Projectile(self.x, CANNON_Y - 34, self.weapon)

    def render(self, screen: pygame.Surface) -> None:
        color = self.weapon.color if self.weapon else IDLE_COLOR
        barrel = pygame.Rect(0, 0, 16, 40)
        barrel.midbottom = (self.x, CANNON_Y)
        pygame.draw.rect(screen, color, barrel, border_radius=6)
        base = [(self.x - HALF_WIDTH, CANNON_Y + 26), (self.x + HALF_WIDTH, CANNON_Y + 26),
                (self.x + 20, CANNON_Y - 6), (self.x - 20, CANNON_Y - 6)]
        pygame.draw.polygon(screen, METAL, base)
        pygame.draw.polygon(screen, color, base, 2)
        if self.weapon:
            draw_gesture_icon(screen, self.weapon.key, (self.x, CANNON_Y + 11), 22, color)
