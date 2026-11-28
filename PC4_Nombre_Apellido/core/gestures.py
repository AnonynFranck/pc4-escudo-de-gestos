"""Traduce las categorías del reconocedor de gestos de MediaPipe a "armas" del juego.

MediaPipe Gesture Recognizer devuelve, por cada mano, una lista de categorías
(por ejemplo "Closed_Fist" con score 0.93). Aquí decidimos qué gestos se usan
y los estabilizamos para que un fotograma ruidoso no cambie el arma.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Weapon:
    key: str  # identificador interno
    label: str  # texto que ve el jugador
    mp_name: str  # nombre de la categoría en MediaPipe
    color: tuple  # color RGB del meteoro y del disparo
    hotkey: str  # tecla de respaldo


WEAPONS = (
    Weapon("fuego", "PUÑO", "Closed_Fist", (255, 96, 64), "1"),
    Weapon("hielo", "PALMA", "Open_Palm", (80, 180, 255), "2"),
    Weapon("planta", "VICTORIA", "Victory", (100, 230, 120), "3"),
    Weapon("rayo", "PULGAR", "Thumb_Up", (255, 215, 64), "4"),
)

_BY_MP_NAME = {w.mp_name: w for w in WEAPONS}
_BY_KEY = {w.key: w for w in WEAPONS}

MIN_GESTURE_SCORE = 0.55  # confianza mínima para aceptar un gesto
FRAMES_TO_SWITCH = 3  # fotogramas seguidos para cambiar de arma
FRAMES_TO_RELEASE = 8  # fotogramas sin gesto válido para dejar de disparar


def weapon_by_key(key: str) -> Weapon:
    return _BY_KEY[key]


def weapon_from_gesture(name: Optional[str], score: float) -> Optional[Weapon]:
    """Devuelve el arma asociada al gesto, o None si no es válido o es poco confiable."""
    if name is None or score < MIN_GESTURE_SCORE:
        return None
    return _BY_MP_NAME.get(name)


@dataclass(frozen=True)
class GestureState:
    """Estado inmutable del estabilizador de gestos."""

    active: Optional[str] = None  # key del arma activa
    candidate: Optional[str] = None
    streak: int = 0
    missing: int = 0


def stabilize(state: GestureState, observed: Optional[Weapon]) -> GestureState:
    """Filtro de histéresis: un gesto debe repetirse varios fotogramas antes de activarse.

    Equivale a una "votación" en el tiempo, similar a cómo un detector de video
    (YOLO en tiempo real) suaviza resultados entre fotogramas consecutivos.
    """
    if observed is None:
        missing = state.missing + 1
        active = None if missing >= FRAMES_TO_RELEASE else state.active
        return GestureState(active=active, candidate=None, streak=0, missing=missing)

    key = observed.key
    streak = state.streak + 1 if state.candidate == key else 1
    active = key if streak >= FRAMES_TO_SWITCH else state.active
    return GestureState(active=active, candidate=key, streak=streak, missing=0)
