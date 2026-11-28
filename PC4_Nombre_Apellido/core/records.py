"""Guarda el mejor puntaje en un JSON local para retar al compañero en la demostración."""
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def load_best(path: Path) -> int:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        best = int(data.get("best", 0))
        return max(best, 0)
    except FileNotFoundError:
        return 0
    except (OSError, ValueError, TypeError, AttributeError) as error:
        log.warning("No se pudo leer %s: %s", path, error)
        return 0


def save_best(path: Path, points: int) -> int:
    """Guarda `points` si supera el récord. Devuelve el récord vigente."""
    best = load_best(path)
    if points <= best:
        return best
    try:
        path.write_text(json.dumps({"best": int(points)}), encoding="utf-8")
    except OSError as error:
        log.warning("No se pudo guardar el récord en %s: %s", path, error)
    return int(points)
