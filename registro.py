"""Configura el registro de operaciones de MiFinanza."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

RUTA_LOG = Path(__file__).resolve().parent / "logs" / "mifinanza.log"


def configurar_logging() -> None:
    """Configure un registro local con rotación y sin datos financieros.

    Raises:
        OSError: Si no es posible crear la carpeta o el archivo de log.
    """
    logger = logging.getLogger("mifinanza")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    # Evita mensajes inesperados en consola si falla el archivo de log.
    logger.addHandler(logging.NullHandler())
    RUTA_LOG.parent.mkdir(parents=True, exist_ok=True)

    handler = RotatingFileHandler(
        RUTA_LOG, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formato)
    logger.addHandler(handler)
