"""Efectos visuales: fondo de estrellas, chispas de explosión y textos flotantes."""
import random
from dataclasses import dataclass, replace

import pygame

from config import SCREEN_HEIGHT, SCREEN_WIDTH
from ui.fonts import text


@dataclass(frozen=True)
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float  # segundos restantes
    color: tuple
    size: float

    def step(self, dt_s: float) -> "Particle":
        return replace(self, x=self.x + self.vx * dt_s, y=self.y + self.vy * dt_s,
                       vy=self.vy + 220 * dt_s, life=self.life - dt_s)


@dataclass(frozen=True)
class FloatingText:
    x: float
    y: float
    message: str
    color: tuple
    life: float = 0.9

    def step(self, dt_s: float) -> "FloatingText":
        return replace(self, y=self.y - 50 * dt_s, life=self.life - dt_s)


def explosion(x: float, y: float, color, count: int = 22) -> list:
    return [
        Particle(x, y, random.uniform(-260, 260), random.uniform(-300, 120),
                 random.uniform(0.35, 0.8), color, random.uniform(2, 5))
        for _ in range(count)
    ]


class Effects:
    def __init__(self) -> None:
        self.particles: list = []
        self.texts: list = []

    def burst(self, x: float, y: float, color) -> None:
        self.particles = self.particles + explosion(x, y, color)

    def say(self, x: float, y: float, message: str, color) -> None:
        self.texts = self.texts + [FloatingText(x, y, message, color)]

    def update(self, dt_s: float) -> None:
        self.particles = [p.step(dt_s) for p in self.particles if p.life > dt_s]
        self.texts = [t.step(dt_s) for t in self.texts if t.life > dt_s]

    def render(self, screen: pygame.Surface) -> None:
        for p in self.particles:
            pygame.draw.circle(screen, p.color, (p.x, p.y), p.size * min(1.0, p.life * 2))
        for t in self.texts:
            text(screen, t.message, 22, t.color, (t.x, t.y), "center", bold=True)


class Starfield:
    """Tres capas de estrellas a distinta velocidad (efecto de profundidad)."""

    LAYERS = ((70, 18.0, 1, (90, 100, 140)), (45, 38.0, 2, (160, 170, 210)), (20, 70.0, 2, (230, 235, 255)))

    def __init__(self) -> None:
        self.stars = [
            [random.uniform(0, SCREEN_WIDTH), random.uniform(0, SCREEN_HEIGHT), speed, size, color]
            for count, speed, size, color in self.LAYERS
            for _ in range(count)
        ]

    def update(self, dt_s: float, boost: float = 1.0) -> None:
        for star in self.stars:
            star[1] += star[2] * dt_s * boost
            if star[1] > SCREEN_HEIGHT:
                star[0], star[1] = random.uniform(0, SCREEN_WIDTH), -2

    def render(self, screen: pygame.Surface) -> None:
        for x, y, _, size, color in self.stars:
            pygame.draw.circle(screen, color, (x, y), size)
