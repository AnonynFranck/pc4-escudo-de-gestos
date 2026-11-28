"""Puntaje, combos y rango final. Todo inmutable: cada evento devuelve un Score nuevo."""
from dataclasses import dataclass, replace

POINTS_PER_HIT = 100
COMBO_STEP = 5  # cada 5 aciertos seguidos sube el multiplicador
MAX_COMBO_MULTIPLIER = 5
SHIELD_BREAK_PENALTY = 500

# Puntaje mínimo para cada rango (de mayor a menor)
RANKS = (("S", 45000), ("A", 30000), ("B", 15000), ("C", 0))


@dataclass(frozen=True)
class Score:
    points: int = 0
    combo: int = 0
    best_combo: int = 0
    hits: int = 0  # meteoros destruidos
    deflected: int = 0  # disparos con el gesto equivocado
    ground_impacts: int = 0  # meteoros que tocaron el suelo
    shields_broken: int = 0


def combo_multiplier(combo: int) -> int:
    return min(1 + combo // COMBO_STEP, MAX_COMBO_MULTIPLIER)


def register_hit(score: Score, phase_multiplier: int = 1) -> Score:
    gained = POINTS_PER_HIT * combo_multiplier(score.combo) * phase_multiplier
    combo = score.combo + 1
    return replace(
        score,
        points=score.points + gained,
        combo=combo,
        best_combo=max(score.best_combo, combo),
        hits=score.hits + 1,
    )


def register_deflect(score: Score) -> Score:
    """El disparo tocó un meteoro de otro color: no hay daño, pero se pierde el combo."""
    return replace(score, combo=0, deflected=score.deflected + 1)


def register_ground_impact(score: Score) -> Score:
    return replace(score, combo=0, ground_impacts=score.ground_impacts + 1)


def register_shield_break(score: Score) -> Score:
    return replace(
        score,
        points=max(0, score.points - SHIELD_BREAK_PENALTY),
        shields_broken=score.shields_broken + 1,
    )


def gesture_accuracy(score: Score) -> float:
    """Porcentaje de impactos hechos con el gesto correcto (0 a 100)."""
    total = score.hits + score.deflected
    return 0.0 if total == 0 else 100.0 * score.hits / total


def rank_for(points: int) -> str:
    for name, minimum in RANKS:
        if points >= minimum:
            return name
    return RANKS[-1][0]
