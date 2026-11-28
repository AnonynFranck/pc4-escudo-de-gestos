"""Funciones geométricas pequeñas y puras."""


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def hand_to_screen_x(hand_x: float, screen_width: int, margin: float = 0.15) -> float:
    """Convierte la posición normalizada de la mano (0..1) en una coordenada X de pantalla.

    Se ignora un margen a cada lado del encuadre para que el jugador no tenga que
    sacar la mano del cuadro para llegar a los bordes del juego.
    """
    usable = 1.0 - 2 * margin
    ratio = clamp((hand_x - margin) / usable, 0.0, 1.0)
    return ratio * screen_width


def smooth(current: float, target: float, factor: float) -> float:
    """Suavizado exponencial: acerca `current` a `target` una fracción `factor`."""
    return current + (target - current) * clamp(factor, 0.0, 1.0)


def circle_hit(ax: float, ay: float, ar: float, bx: float, by: float, br: float) -> bool:
    dx, dy = ax - bx, ay - by
    return dx * dx + dy * dy <= (ar + br) ** 2
