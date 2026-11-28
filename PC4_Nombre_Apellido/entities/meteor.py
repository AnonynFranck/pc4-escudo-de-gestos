"""Meteoros: cada uno lleva el color y el ícono del gesto que lo destruye."""
import math
import random

import pygame

from config import SCREEN_WIDTH
from core.gestures import Weapon
from ui.icons import draw_gesture_icon

MIN_RADIUS = 26
MAX_RADIUS = 34
DRIFT_SPEED = 45.0


def _darken(color, factor: float):
    return tuple(int(c * factor) for c in color)


def _render_rock(weapon: Weapon, radius: int) -> pygame.Surface:
    size = radius * 2 + 16
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size / 2
    pygame.draw.circle(surf, (*weapon.color, 70), (center, center), radius + 7)
    points = []
    for i in range(11):
        angle = i / 11 * math.tau
        r = radius * random.uniform(0.86, 1.0)
        points.append((center + math.cos(angle) * r, center + math.sin(angle) * r))
    pygame.draw.polygon(surf, _darken(weapon.color, 0.45), points)
    pygame.draw.polygon(surf, weapon.color, points, 3)
    draw_gesture_icon(surf, weapon.key, (center, center), radius * 1.25, (245, 245, 255))
    return surf


class Meteor:
    def __init__(self, weapon: Weapon, speed: float, drift: bool) -> None:
        self.weapon = weapon
        self.radius = random.randint(MIN_RADIUS, MAX_RADIUS)
        self.x = float(random.randint(self.radius + 10, SCREEN_WIDTH - self.radius - 10))
        self.y = float(-self.radius - 10)
        self.vy = speed
        self.vx = random.choice((-1, 1)) * DRIFT_SPEED * random.uniform(0.5, 1.0) if drift else 0.0
        self.surf = _render_rock(weapon, self.radius)
        self.flash_ms = 0.0  # destello blanco cuando recibe un disparo equivocado

    def update(self, dt_s: float) -> None:
        self.x += self.vx * dt_s
        self.y += self.vy * dt_s
        if self.x < self.radius or self.x > SCREEN_WIDTH - self.radius:
            self.vx = -self.vx
            self.x = min(max(self.x, self.radius), SCREEN_WIDTH - self.radius)
        self.flash_ms = max(0.0, self.flash_ms - dt_s * 1000)

    def render(self, screen: pygame.Surface) -> None:
        rect = self.surf.get_rect(center=(self.x, self.y))
        screen.blit(self.surf, rect)
        if self.flash_ms > 0:
            pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius + 4, 3)
