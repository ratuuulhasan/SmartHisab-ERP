"""Passenger startup module. Select the virtualenv interpreter in the hosting panel."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production") != "config.settings.production":
    raise RuntimeError("Passenger requires production settings")

from config.wsgi import application
