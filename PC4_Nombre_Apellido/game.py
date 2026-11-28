"""Bucle principal de Escudo de Gestos.

Cada fotograma: 1) leer la cámara y la IA, 2) procesar teclado, 3) actualizar
el mundo, 4) dibujar. Estados: MENÚ -> JUGANDO <-> PAUSA -> RESULTADOS.
"""
import random
from enum import Enum, auto
from typing import Optional

import pygame

from config import (COLOR_BG, COLOR_DANGER, FPS, GAME_DURATION_S, GROUND_Y, HAND_LOST_GRACE_MS,
                    MAX_DELTA_MS, RECORDS_FILE, SCREEN_HEIGHT, SCREEN_WIDTH, SHIELD_DAMAGE, SHIELD_MAX,
                    SHIELD_REGEN_PER_S, START_HOLD_MS)
from core import scoring
from core.geometry import circle_hit, hand_to_screen_x
from core.gestures import WEAPONS, GestureState, Weapon, stabilize, weapon_by_key, weapon_from_gesture
from core.phases import PHASES, phase_index_at
from core.records import load_best, save_best
from entities.cannon import Cannon
from entities.effects import Effects, Starfield
from entities.meteor import Meteor
from ui import hud, screens
from ui.vision_view import hologram_surface, preview_surface
from vision.source import VisionSource

BANNER_S = 2.6
RESULTS_LOCK_S = 2.0  # evita reiniciar sin querer si la palma sigue abierta al terminar
HOLO_COLOR = (70, 150, 255)
NEUTRAL_SKELETON = (180, 180, 200)
DOUBLE_SPAWN_CHANCE = 0.25  # probabilidad de que caigan dos meteoros a la vez en la fase final


class State(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    RESULTS = auto()


class Game:
    def __init__(self, vision: VisionSource, duration_s: float = GAME_DURATION_S) -> None:
        pygame.init()
        pygame.display.set_caption("Escudo de Gestos · MediaPipe")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.vision = vision
        self.duration_s = duration_s
        self.running = True
        self.state = State.MENU
        self.time_s = 0.0  # reloj para animaciones (siempre avanza)
        self.best = load_best(RECORDS_FILE)
        self.starfield = Starfield()

        # Visión
        self.gesture_state = GestureState()
        self.preview: Optional[pygame.Surface] = None
        self.hologram: Optional[pygame.Surface] = None
        self.last_hand_s = -999.0
        self.keyboard_weapon: Optional[Weapon] = None
        self.start_hold_ms = 0.0
        self.results_since_s = 0.0
        self._new_round()

    # ------------------------------------------------------------------ partida
    def _new_round(self) -> None:
        self.cannon = Cannon()
        self.meteors: list = []
        self.projectiles: list = []
        self.effects = Effects()
        self.score = scoring.Score()
        self.shield = SHIELD_MAX
        self.elapsed_s = 0.0
        self.spawn_in_s = 1.0
        self.phase_index = -1
        self.banner_left_s = 0.0
        self.is_record = False

    def _start(self) -> None:
        self._new_round()
        self.start_hold_ms = 0.0
        self.state = State.PLAYING

    def _finish(self) -> None:
        previous = self.best
        self.best = save_best(RECORDS_FILE, self.score.points)
        self.is_record = self.score.points > previous
        self.results_since_s = self.time_s
        self.state = State.RESULTS

    @property
    def phase(self):
        return PHASES[max(self.phase_index, 0)]

    @property
    def active_weapon(self) -> Optional[Weapon]:
        if self.gesture_state.active:
            return weapon_by_key(self.gesture_state.active)
        return self.keyboard_weapon

    @property
    def hand_lost(self) -> bool:
        return self.preview is not None and (self.time_s - self.last_hand_s) * 1000 > HAND_LOST_GRACE_MS

    # ------------------------------------------------------------------ bucle
    def run(self) -> None:
        try:
            while self.running:
                dt_s = min(self.clock.tick(FPS), MAX_DELTA_MS) / 1000
                self.time_s += dt_s
                self._read_vision()
                self._handle_events()
                self._update(dt_s)
                self._render()
        finally:
            self.vision.close()
            pygame.quit()

    def _read_vision(self) -> None:
        frame = self.vision.poll()
        if frame is None:
            return
        hand = frame.hand
        observed = weapon_from_gesture(hand.gesture, hand.score) if hand else None
        self.gesture_state = stabilize(self.gesture_state, observed)
        if hand is not None:
            self.last_hand_s = self.time_s
            self.cannon.aim_at(hand_to_screen_x(hand.x, SCREEN_WIDTH))
        weapon = self.active_weapon
        self.preview = preview_surface(frame.rgb, hand, weapon.color if weapon else NEUTRAL_SKELETON)
        if frame.mask is not None:
            self.hologram = hologram_surface(frame.mask, HOLO_COLOR, (SCREEN_WIDTH, SCREEN_WIDTH * 3 // 4))

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._on_key(event.key)

    def _on_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self.running = False
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.state in (State.MENU, State.RESULTS):
            self._start()
        elif key == pygame.K_p and self.state in (State.PLAYING, State.PAUSED):
            self.state = State.PAUSED if self.state == State.PLAYING else State.PLAYING
        elif key == pygame.K_0:
            self.keyboard_weapon = None
        else:
            for weapon in WEAPONS:
                if key == pygame.key.key_code(weapon.hotkey):
                    self.keyboard_weapon = weapon

    # ------------------------------------------------------------------ actualizar
    def _update(self, dt_s: float) -> None:
        self.starfield.update(dt_s, boost=1 + max(self.phase_index, 0) * 0.6)
        if self.state in (State.MENU, State.RESULTS):
            self._update_start_gesture(dt_s)
        elif self.state == State.PLAYING:
            self._update_playing(dt_s)

    def _update_start_gesture(self, dt_s: float) -> None:
        locked = self.state == State.RESULTS and self.time_s - self.results_since_s < RESULTS_LOCK_S
        palm_open = self.gesture_state.active == "hielo"
        self.start_hold_ms = self.start_hold_ms + dt_s * 1000 if palm_open and not locked else 0.0
        if self.start_hold_ms >= START_HOLD_MS:
            self._start()

    def _update_playing(self, dt_s: float) -> None:
        self.elapsed_s += dt_s
        if self.elapsed_s >= self.duration_s:
            self._finish()
            return
        self._update_phase()
        self._spawn(dt_s)

        keys = pygame.key.get_pressed()
        direction = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        if direction:
            self.cannon.nudge(direction, dt_s)
        self.cannon.weapon = self.active_weapon
        shot = self.cannon.update(dt_s)
        if shot is not None:
            self.projectiles = self.projectiles + [shot]

        for entity in (*self.projectiles, *self.meteors):
            entity.update(dt_s)
        self.projectiles = [p for p in self.projectiles if not p.gone]
        self._resolve_collisions()
        self._resolve_ground()
        self.shield = min(SHIELD_MAX, self.shield + SHIELD_REGEN_PER_S * dt_s)
        self.effects.update(dt_s)
        self.banner_left_s = max(0.0, self.banner_left_s - dt_s)

    def _update_phase(self) -> None:
        index = phase_index_at(self.elapsed_s, self.duration_s)
        if index != self.phase_index:
            self.phase_index = index
            self.banner_left_s = BANNER_S

    def _spawn(self, dt_s: float) -> None:
        self.spawn_in_s -= dt_s
        if self.spawn_in_s > 0:
            return
        phase = self.phase
        count = 2 if phase.points_multiplier > 1 and random.random() < DOUBLE_SPAWN_CHANCE else 1
        new = [
            Meteor(random.choice(WEAPONS[:phase.weapon_count]),
                   random.uniform(phase.speed_min, phase.speed_max), phase.drift)
            for _ in range(count)
        ]
        self.meteors = self.meteors + new
        self.spawn_in_s = phase.spawn_every_s * random.uniform(0.8, 1.2)

    def _resolve_collisions(self) -> None:
        destroyed, used = set(), set()
        for p in self.projectiles:
            for m in self.meteors:
                if id(m) in destroyed or not circle_hit(p.x, p.y, p.radius, m.x, m.y, m.radius):
                    continue
                used.add(id(p))
                if p.weapon.key == m.weapon.key:
                    before = self.score.points
                    self.score = scoring.register_hit(self.score, self.phase.points_multiplier)
                    destroyed.add(id(m))
                    self.effects.burst(m.x, m.y, m.weapon.color)
                    self.effects.say(m.x, m.y - 30, f"+{self.score.points - before}", m.weapon.color)
                else:
                    self.score = scoring.register_deflect(self.score)
                    m.flash_ms = 220
                    self.effects.say(m.x, m.y - 30, f"¡Usa {m.weapon.label}!", (255, 255, 255))
                break
        self.projectiles = [p for p in self.projectiles if id(p) not in used]
        self.meteors = [m for m in self.meteors if id(m) not in destroyed]

    def _resolve_ground(self) -> None:
        landed = [m for m in self.meteors if m.y + m.radius >= GROUND_Y]
        if not landed:
            return
        self.meteors = [m for m in self.meteors if m.y + m.radius < GROUND_Y]
        for m in landed:
            self.score = scoring.register_ground_impact(self.score)
            self.shield -= SHIELD_DAMAGE
            self.effects.burst(m.x, GROUND_Y, COLOR_DANGER)
        if self.shield <= 0:
            self.score = scoring.register_shield_break(self.score)
            self.shield = SHIELD_MAX
            self.effects.say(SCREEN_WIDTH / 2, GROUND_Y - 80,
                             f"¡ESCUDO ROTO! -{scoring.SHIELD_BREAK_PENALTY}", COLOR_DANGER)

    # ------------------------------------------------------------------ dibujar
    def _render(self) -> None:
        self.screen.fill(COLOR_BG)
        if self.hologram is not None:
            self.screen.blit(self.hologram, (0, (SCREEN_HEIGHT - self.hologram.get_height()) // 2))
        self.starfield.render(self.screen)
        hud.draw_ground(self.screen, self.shield, self.time_s)

        if self.state == State.MENU:
            screens.draw_menu(self.screen, self.start_hold_ms / START_HOLD_MS, self.duration_s, self.time_s)
            self._draw_preview(hud.MENU_PREVIEW_POS)
        else:
            if self.state != State.RESULTS:
                # Se dibuja ANTES que los meteoros para no taparlos.
                self._draw_preview(hud.PLAY_PREVIEW_POS)
            self._render_world()
        pygame.display.flip()

    def _draw_preview(self, topleft) -> None:
        hud.draw_preview(self.screen, self.preview, self.vision.status, self.hand_lost, topleft)

    def _render_world(self) -> None:
        for entity in (*self.meteors, *self.projectiles):
            entity.render(self.screen)
        self.cannon.render(self.screen)
        self.effects.render(self.screen)
        weapon = self.active_weapon
        hud.draw_legend(self.screen, self.phase.weapon_count, weapon.key if weapon else None)
        hud.draw_top_bar(self.screen, self.duration_s - self.elapsed_s, self.phase, self.score,
                         self.shield, self.best)
        if self.banner_left_s > 0 and self.state == State.PLAYING:
            screens.draw_phase_banner(self.screen, self.phase, 1 - self.banner_left_s / BANNER_S)
        if self.state == State.PAUSED:
            screens.draw_pause(self.screen)
        elif self.state == State.RESULTS:
            screens.draw_results(self.screen, self.score, self.best, self.is_record)
