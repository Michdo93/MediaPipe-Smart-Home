"""Eigene statische Gesten aus Hand-Landmarken lernen – ohne TensorFlow (Kapitel 10).

Merkmale: die 21 Punkte in Pixeln (handformen.pixel), relativ zum Handgelenk, auf die
Handgröße normiert und für linke Hände gespiegelt. Klassifiziert wird mit den k nächsten
Nachbarn (k-NN). Das läuft auf jedem Rechner und braucht nur NumPy.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np

from . import handformen


def merkmale(landmarken, breite: int, hoehe: int, seite: str = "Right") -> np.ndarray:
    p = np.array([(q.x, q.y, q.z) for q in handformen.pixel(landmarken, breite, hoehe)])
    p -= p[0]                                   # Handgelenk in den Ursprung
    groesse = np.linalg.norm(p[9])              # Handgelenk -> Mittelfingeransatz
    if groesse > 0:
        p /= groesse
    if seite == "Left":                         # linke Hand spiegeln
        p[:, 0] *= -1
    return p.flatten().astype(np.float32)


class Klassifikator:
    def __init__(self, k: int = 5):
        self.k = k
        self.x = np.zeros((0, 63), np.float32)
        self.y: List[str] = []

    def lernen(self, x: np.ndarray, y: Sequence[str]) -> "Klassifikator":
        self.x = np.asarray(x, np.float32)
        self.y = list(y)
        return self

    def vorhersagen(self, m: np.ndarray) -> Tuple[str, float]:
        """Geste und Anteil der Nachbarn, die dafür stimmen (0..1)."""
        d = np.linalg.norm(self.x - m, axis=1)
        nachbarn = np.argsort(d)[: self.k]
        stimmen = Counter(self.y[i] for i in nachbarn)
        geste, anzahl = stimmen.most_common(1)[0]
        return geste, anzahl / len(nachbarn)

    def speichern(self, datei: str) -> None:
        np.savez(datei, x=self.x, y=np.array(self.y), k=self.k)

    @classmethod
    def laden(cls, datei: str) -> "Klassifikator":
        d = np.load(datei)
        return cls(int(d["k"])).lernen(d["x"], [str(v) for v in d["y"]])


def aus_ordner(erkenner, ordner: str, aufgaben, quellen
               ) -> Tuple[np.ndarray, List[str], List[str]]:
    """Merkmale aller Bilder eines Ordners mit Unterordner je Geste; Bilder ohne Hand
    werden übersprungen. Gibt Merkmale, Gesten und Dateinamen zurück."""
    xs, ys, namen = [], [], []
    for unter in sorted(p for p in Path(ordner).iterdir() if p.is_dir()):
        for bild in quellen.OrdnerQuelle(str(unter)):
            r = erkenner.detect(aufgaben.mp_bild(bild.bgr))
            if not r.hand_landmarks:
                continue
            h, w = bild.bgr.shape[:2]
            seite = r.handedness[0][0].category_name
            xs.append(merkmale(r.hand_landmarks[0], w, h, seite))
            ys.append(unter.name)
            namen.append(bild.name)
    return np.array(xs), ys, namen


def aufteilen(n: int, anteil: float = 0.8, seed: int = 42):
    """Zufällige, reproduzierbare Aufteilung in Training und Test."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(n)
    grenze = int(n * anteil)
    return idx[:grenze], idx[grenze:]
