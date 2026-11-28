"""Constantes globales de Escudo de Gestos."""
from pathlib import Path

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
MAX_DELTA_MS = 100  # evita saltos grandes si la PC se congela un instante

GAME_DURATION_S = 300  # la partida dura exactamente 5 minutos

PROJECT_DIR = Path(__file__).resolve().parent
MODELS_DIR = PROJECT_DIR / "models"
GESTURE_MODEL = MODELS_DIR / "gesture_recognizer.task"
SEGMENTER_MODEL = MODELS_DIR / "selfie_segmenter.tflite"
RECORDS_FILE = PROJECT_DIR / "records.json"

# Cámara
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
HAND_LOST_GRACE_MS = 600  # tras este tiempo sin ver la mano, se avisa al jugador

# Jugabilidad
SHIELD_MAX = 100.0
SHIELD_DAMAGE = 12.0  # daño cuando un meteoro toca el suelo
SHIELD_REGEN_PER_S = 1.5
FIRE_INTERVAL_MS = 260
PROJECTILE_SPEED = 620.0  # píxeles por segundo
START_HOLD_MS = 1500  # mantener PALMA este tiempo para empezar sin teclado
CANNON_Y = SCREEN_HEIGHT - 70
GROUND_Y = SCREEN_HEIGHT - 40

# Colores base de la interfaz
COLOR_BG = (8, 10, 24)
COLOR_TEXT = (235, 238, 255)
COLOR_MUTED = (140, 150, 190)
COLOR_DANGER = (255, 80, 90)
COLOR_SHIELD = (90, 200, 255)
