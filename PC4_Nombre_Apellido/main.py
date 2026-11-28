"""Punto de entrada: python main.py [--camara N] [--duracion S] [--sin-silueta] [--sin-camara]."""
import argparse
import logging
import os

# Silencia los mensajes internos de MediaPipe/TensorFlow Lite en la consola.
os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

from config import GAME_DURATION_S  # noqa: E402
from game import Game  # noqa: E402
from vision.source import NoVision, open_vision  # noqa: E402

MIN_DURATION_S = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Escudo de Gestos: defiende la ciudad con tu mano.")
    parser.add_argument("--camara", type=int, default=0, help="Índice de la cámara (0 por defecto)")
    parser.add_argument("--duracion", type=int, default=GAME_DURATION_S,
                        help="Duración de la partida en segundos (300 = 5 minutos)")
    parser.add_argument("--sin-silueta", action="store_true", help="Desactiva la segmentación (más FPS)")
    parser.add_argument("--sin-camara", action="store_true", help="Jugar solo con teclado")
    args = parser.parse_args()
    if args.duracion < MIN_DURATION_S:
        parser.error(f"--duracion debe ser al menos {MIN_DURATION_S} segundos")
    if args.camara < 0:
        parser.error("--camara no puede ser negativo")
    return args


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = parse_args()
    vision = (NoVision("Modo teclado: flechas para mover y teclas 1-4 para el gesto.")
              if args.sin_camara else open_vision(args.camara, not args.sin_silueta))
    Game(vision, duration_s=args.duracion).run()


if __name__ == "__main__":
    main()
