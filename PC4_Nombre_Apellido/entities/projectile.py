"""Disparos de energía del cañón."""
import pygame

from config import PROJECTILE_SPEED
from core.gestures import Weapon

RADIUS = 7


class Projectile:
    def __init__(self, x: float, y: float, weapon: Weapon) -> None:
        self.x, self.y = x, y
        self.weapon = weapon
        self.radius = RADIUS

    def update(self, dt_s: float) -> None:
        self.y -= PROJECTILE_SPEED * dt_s

    @property
    def gone(self) -> bool:
        return self.y < -20

    def render(self, screen: pygame.Surface) -> None:
        glow = pygame.Rect(0, 0, 14, 30)
        glow.center = (self.x, self.y + 6)
        pygame.draw.ellipse(screen, self.weapon.color, glow)
        core = glow.inflate(-8, -10)
        pygame.draw.ellipse(screen, (255, 255, 255), core)
