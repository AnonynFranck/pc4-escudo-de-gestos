"""Prueba de humo: simula una partida completa sin cámara ni ventana real."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

import game as game_module  # noqa: E402
from vision.tracker import HandReading, VisionFrame  # noqa: E402

GESTURES = ("Closed_Fist", "Open_Palm", "Victory", "Thumb_Up")


class FakeVision:
    """Mano que barre la pantalla y cambia de gesto cada segundo."""

    status = ""

    def __init__(self) -> None:
        self.t = 0
        self.closed = False
        self.fixed_gesture = None

    def poll(self):
        self.t += 1
        x = 0.5 + 0.35 * np.sin(self.t / 20)
        gesture = self.fixed_gesture or GESTURES[(self.t // 30) % len(GESTURES)]
        landmarks = tuple((x + 0.01 * i, 0.5) for i in range(21))
        hand = HandReading(x=x, y=0.5, gesture=gesture, score=0.9, landmarks=landmarks)
        mask = np.zeros((48, 64), dtype=np.float32)
        return VisionFrame(rgb=np.zeros((48, 64, 3), dtype=np.uint8), hand=hand, mask=mask)

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def game(tmp_path, monkeypatch):
    monkeypatch.setattr(game_module, "RECORDS_FILE", tmp_path / "records.json")
    return game_module.Game(FakeVision(), duration_s=60)


def step(g, frames: int, dt: float = 1 / 30) -> None:
    for _ in range(frames):
        g.time_s += dt
        g._read_vision()
        g._update(dt)
        g._render()


def test_full_round_reaches_results(game):
    game._start()
    step(game, 60 * 30 + 5)
    assert game.state is game_module.State.RESULTS
    assert game.phase_index == 3
    assert game.score.hits + game.score.deflected + game.score.ground_impacts > 0
    assert game.best == game.score.points


def test_open_palm_starts_game_from_menu(game):
    game.vision.fixed_gesture = "Open_Palm"
    step(game, 30)
    assert game.state is game_module.State.MENU  # 1 s no basta: hay que mantenerla 1,5 s
    step(game, 25)
    assert game.state is game_module.State.PLAYING


def test_pause_freezes_timer(game):
    game._start()
    step(game, 30)
    game._on_key(game_module.pygame.K_p)
    before = game.elapsed_s
    step(game, 30)
    assert game.elapsed_s == before
    game._on_key(game_module.pygame.K_p)
    assert game.state is game_module.State.PLAYING


def test_shield_break_resets_shield_and_penalizes(game):
    game._start()
    game.shield = 1
    meteor = game_module.Meteor(game_module.WEAPONS[0], 100, False)
    meteor.y = game_module.GROUND_Y
    game.meteors = [meteor]
    game._resolve_ground()
    assert game.shield == game_module.SHIELD_MAX
    assert game.score.shields_broken == 1


def test_run_closes_vision_on_exit(game):
    game.running = False
    game.run()
    assert game.vision.closed
