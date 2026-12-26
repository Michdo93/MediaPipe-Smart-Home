"""config/config.yaml laden – mit Grundwerten für alles, was fehlt (Kapitel 21).

Adresse und Token von openHAB dürfen auch aus OPENHAB_URL und OPENHAB_TOKEN kommen.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

REPO = Path(__file__).resolve().parent.parent
STANDARD = REPO / "config" / "config.yaml"

GRUNDWERTE: Dict[str, Any] = {
    "kamera": {"quelle": "0", "breite": 640, "hoehe": 480, "name": "wohnzimmer"},
    "openhab": {"url": "http://localhost:8080", "token": "", "min_abstand": 0.2},
    "items": {"privat": "iMediaPipe_Privat", "status": "iMediaPipe_Status",
              "bildrate": "iMediaPipe_Bildrate", "geste": "iMediaPipe_Letzte_Geste"},
}


def _mischen(basis, extra):
    erg = copy.deepcopy(basis)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(erg.get(k), dict):
            erg[k] = _mischen(erg[k], v)
        else:
            erg[k] = v
    return erg


def laden(pfad: Optional[str] = None) -> Dict[str, Any]:
    p = Path(pfad) if pfad else STANDARD
    daten = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {}
    cfg = _mischen(GRUNDWERTE, daten or {})
    if os.environ.get("OPENHAB_URL"):
        cfg["openhab"]["url"] = os.environ["OPENHAB_URL"]
    if os.environ.get("OPENHAB_TOKEN"):
        cfg["openhab"]["token"] = os.environ["OPENHAB_TOKEN"]
    return cfg
