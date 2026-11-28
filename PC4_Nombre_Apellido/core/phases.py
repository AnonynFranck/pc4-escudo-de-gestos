"""Las 4 fases de la partida de 5 minutos.

Los tiempos están escritos para 300 s, pero se escalan si se cambia la duración
(por ejemplo `--duracion 60` para un ensayo rápido).
"""
from dataclasses import dataclass

from config import GAME_DURATION_S


@dataclass(frozen=True)
class Phase:
    title: str
    hint: str
    start_s: float  # inicio, en una partida de 300 s
    weapon_count: int  # cuántos gestos distintos aparecen
    spawn_every_s: float  # cada cuánto cae un meteoro
    speed_min: float  # px/s
    speed_max: float
    drift: bool  # meteoros que caen en diagonal
    points_multiplier: int


PHASES = (
    Phase("FASE 1 · CALENTAMIENTO", "Solo PUÑO y PALMA", 0, 2, 1.6, 60, 90, False, 1),
    Phase("FASE 2 · LLUVIA", "Nuevo gesto: VICTORIA", 60, 3, 1.25, 75, 110, False, 1),
    Phase("FASE 3 · TORMENTA", "Nuevo gesto: PULGAR · meteoros en diagonal", 150, 4, 1.0, 85, 130, True, 1),
    Phase("FASE 4 · ASALTO FINAL", "¡Último minuto! Puntos x2", 240, 4, 0.75, 100, 155, True, 2),
)


def phase_index_at(elapsed_s: float, duration_s: float = GAME_DURATION_S) -> int:
    """Índice de la fase activa para el tiempo transcurrido."""
    if duration_s <= 0:
        raise ValueError("La duración debe ser positiva")
    scale = duration_s / GAME_DURATION_S
    index = 0
    for i, phase in enumerate(PHASES):
        if elapsed_s >= phase.start_s * scale:
            index = i
    return index


def phase_at(elapsed_s: float, duration_s: float = GAME_DURATION_S) -> Phase:
    return PHASES[phase_index_at(elapsed_s, duration_s)]
