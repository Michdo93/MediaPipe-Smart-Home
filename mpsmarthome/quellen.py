"""Bildquellen (Kapitel 4): Webcam, Pi-Kamera, IP-Kamera, Videodatei, Bilderordner.

Alle Quellen liefern Bilder im BGR-Format von OpenCV zusammen mit einem Zeitstempel in
Millisekunden. Den Zeitstempel braucht MediaPipe im Laufmodus VIDEO und LIVE_STREAM.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional

import cv2
import numpy as np

BILDENDUNGEN = {".jpg", ".jpeg", ".png", ".bmp"}


@dataclass
class Bild:
    bgr: np.ndarray       # Höhe x Breite x 3, uint8
    zeit_ms: int          # monoton steigend
    nummer: int           # fortlaufend ab 0
    name: str = ""        # Dateiname bei Bilderordnern

    @property
    def rgb(self) -> np.ndarray:
        return cv2.cvtColor(self.bgr, cv2.COLOR_BGR2RGB)


class Quelle:
    """Gemeinsame Schnittstelle: for bild in quelle: ..."""
    beschreibung = ""

    def __iter__(self) -> Iterator[Bild]:
        raise NotImplementedError

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class OpenCVQuelle(Quelle):
    """Webcam (Nummer), Videodatei oder Netzwerkstrom (rtsp://, http://)."""

    def __init__(self, ziel, breite: int = 0, hoehe: int = 0, fps: float = 0):
        self.ziel = ziel
        self.cap = cv2.VideoCapture(ziel)
        if not self.cap.isOpened():
            raise RuntimeError(f"Quelle {ziel!r} lässt sich nicht öffnen")
        if breite and hoehe:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, breite)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, hoehe)
        if fps:
            self.cap.set(cv2.CAP_PROP_FPS, fps)
        self.datei = isinstance(ziel, str) and Path(ziel).exists()
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        art = "Videodatei" if self.datei else "Kamera/Strom"
        self.beschreibung = f"{art} {ziel} ({w}x{h}, {self.fps:.0f} fps)"

    def __iter__(self) -> Iterator[Bild]:
        start = time.monotonic()
        n = 0
        while True:
            ok, bgr = self.cap.read()
            if not ok:
                return
            if self.datei:
                # Videodatei: Zeit aus der Bildnummer, damit Ergebnisse reproduzierbar sind
                zeit_ms = int(n * 1000 / self.fps)
            else:
                zeit_ms = int((time.monotonic() - start) * 1000)
            yield Bild(bgr, zeit_ms, n)
            n += 1

    def close(self) -> None:
        self.cap.release()


class OrdnerQuelle(Quelle):
    """Alle Bilder eines Ordners in alphabetischer Reihenfolge (z. B. Testfotos)."""

    def __init__(self, ordner: str, fps: float = 10.0):
        self.dateien = sorted(p for p in Path(ordner).rglob("*")
                              if p.suffix.lower() in BILDENDUNGEN)
        if not self.dateien:
            raise RuntimeError(f"keine Bilder in {ordner}")
        self.fps = fps
        self.beschreibung = f"Bilderordner {ordner} ({len(self.dateien)} Bilder)"

    def __iter__(self) -> Iterator[Bild]:
        for n, p in enumerate(self.dateien):
            bgr = cv2.imread(str(p))
            if bgr is None:
                continue
            yield Bild(bgr, int(n * 1000 / self.fps), n, str(p))


class PiKamera(Quelle):
    """Raspberry-Pi-Kameramodul über picamera2 (Kapitel 4 und 20)."""

    def __init__(self, breite: int = 640, hoehe: int = 480):
        from picamera2 import Picamera2   # nur auf dem Raspberry Pi installiert
        self.cam = Picamera2()
        cfg = self.cam.create_video_configuration(
            main={"size": (breite, hoehe), "format": "RGB888"})
        self.cam.configure(cfg)
        self.cam.start()
        self.beschreibung = f"Pi-Kamera ({breite}x{hoehe})"

    def __iter__(self) -> Iterator[Bild]:
        start = time.monotonic()
        n = 0
        while True:
            # „RGB888“ liefert bei picamera2 die Bytes in der Reihenfolge B, G, R
            bgr = self.cam.capture_array("main")
            yield Bild(bgr, int((time.monotonic() - start) * 1000), n)
            n += 1

    def close(self) -> None:
        self.cam.stop()


def oeffnen(ziel: str, breite: int = 0, hoehe: int = 0, fps: float = 0) -> Quelle:
    """Quelle aus einer Angabe wie „0“, „picam“, „rtsp://…“, „clip.mp4“ oder „ordner/“."""
    if ziel == "picam":
        return PiKamera(breite or 640, hoehe or 480)
    if ziel.isdigit():
        return OpenCVQuelle(int(ziel), breite, hoehe, fps)
    if Path(ziel).is_dir():
        return OrdnerQuelle(ziel, fps or 10.0)
    return OpenCVQuelle(ziel, breite, hoehe, fps)


def begrenzt(quelle: Quelle, max_bilder: Optional[int]) -> Iterator[Bild]:
    for bild in quelle:
        if max_bilder is not None and bild.nummer >= max_bilder:
            return
        yield bild
