"""Gemeinsame Kommandozeilen-Optionen der Beispielprogramme."""
from __future__ import annotations

import argparse
import atexit
import logging
import os
import sys
import threading

import cv2


def parser(beschreibung: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=beschreibung)
    p.add_argument("--quelle", default="0",
                   help="0 = erste Webcam, picam, rtsp://…, Videodatei oder Bilderordner")
    p.add_argument("--breite", type=int, default=0, help="gewünschte Bildbreite")
    p.add_argument("--hoehe", type=int, default=0, help="gewünschte Bildhöhe")
    p.add_argument("--max-bilder", type=int, default=None, help="nach N Bildern aufhören")
    p.add_argument("--ohne-fenster", action="store_true",
                   help="kein Vorschaufenster (z. B. per SSH oder als Dienst)")
    p.add_argument("-v", "--verbose", action="store_true", help="ausführliche Ausgabe")
    return p


# Startmeldungen von MediaPipe/LiteRT auf stderr, die wir ausblenden (Kapitel 3)
RAUSCHEN = ("INFO: ", "WARNING: [model_load.cc", "W0000 ", "I0000 ",
            "WARNING: All log messages before absl", "WARNING: Logging before InitGoogle")


def stderr_filtern() -> None:
    """stderr durch einen Filter leiten, der nur das Rauschen der C++-Bibliotheken
    verschluckt. Echte Fehlermeldungen und Python-Tracebacks bleiben sichtbar.
    Mit MP_ALLE_MELDUNGEN=1 sieht man wieder alles."""
    if os.environ.get("MP_ALLE_MELDUNGEN"):
        return
    lesen, schreiben = os.pipe()
    original = os.dup(2)            # echtes stderr für den Filter
    zurueck = os.dup(2)             # echtes stderr zum Wiederherstellen am Ende
    os.dup2(schreiben, 2)
    os.close(schreiben)

    def weiterleiten():
        with os.fdopen(lesen, "rb") as rein, os.fdopen(original, "wb", buffering=0) as raus:
            for zeile in rein:
                if not zeile.decode(errors="replace").startswith(RAUSCHEN):
                    raus.write(zeile)

    faden = threading.Thread(target=weiterleiten, daemon=True)
    faden.start()

    def beenden():
        sys.stderr.flush()
        os.dup2(zurueck, 2)         # schließt das Schreibende der Pipe -> Filter endet
        faden.join(timeout=2)

    atexit.register(beenden)


def kurze_fehler(verbose: bool = False) -> None:
    """Erwartbare Fehler (Kamera, Datei, Modell, Verbindung) als eine Zeile melden.
    Mit -v/--verbose gibt es den vollständigen Traceback."""
    if verbose:
        return
    cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)
    vorher = sys.excepthook

    def melden(art, fehler, verlauf):
        if issubclass(art, (RuntimeError, OSError, ValueError, KeyError)):
            print(f"Fehler: {fehler}", file=sys.stderr)
            print("  (vollständige Meldung mit --verbose)", file=sys.stderr)
            sys.exit(1)
        vorher(art, fehler, verlauf)

    sys.excepthook = melden


def logging_einrichten(verbose: bool = False) -> None:
    stderr_filtern()
    kurze_fehler(verbose)
    logging.basicConfig(level=logging.DEBUG if verbose else logging.INFO,
                        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
                        datefmt="%H:%M:%S")


def fenster(args, titel: str, bgr) -> bool:
    """Bild anzeigen; False, wenn der Benutzer q oder Esc drückt."""
    if args.ohne_fenster:
        return True
    cv2.imshow(titel, bgr)
    return cv2.waitKey(1) & 0xFF not in (ord("q"), 27)


def aufraeumen(args) -> None:
    if not args.ohne_fenster:
        cv2.destroyAllWindows()
