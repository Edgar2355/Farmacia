"""Servicio centralizado de logging rotativo para Farmacia CUCEI."""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

RUTA_PROYECTO = Path(__file__).resolve().parents[2]
CARPETA_LOGS = RUTA_PROYECTO / "logs"
ARCHIVO_LOG = CARPETA_LOGS / "farmacia.log"


def obtener_logger(nombre="farmacia"):
    """Devuelve un logger configurado con archivo rotativo (máx. 1 MB x 3 respaldos)."""
    logger = logging.getLogger(nombre)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formato = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    try:
        CARPETA_LOGS.mkdir(parents=True, exist_ok=True)
        manejador_archivo = RotatingFileHandler(
            ARCHIVO_LOG,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        manejador_archivo.setFormatter(formato)
        logger.addHandler(manejador_archivo)
    except OSError:
        # Fallback a consola si el directorio no tiene permisos de escritura
        manejador_consola = logging.StreamHandler()
        manejador_consola.setFormatter(formato)
        logger.addHandler(manejador_consola)

    logger.propagate = False
    return logger
