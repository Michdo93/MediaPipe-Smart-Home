"""Testvideos für bewegte Gesten aus einem Handfoto erzeugen (Kapitel 9).

Ohne Kamera lassen sich Wischen, Kreis und Drehen nicht aufnehmen. Dieses Programm
schiebt ein Foto aus testdaten/rps/paper über eine Fläche in der Farbe der Wand:
nach rechts, nach links, im Kreis und gedreht. Das Ergebnis sind vier kurze Videos
mit 30 Bildern/s in testdaten/bewegt/.
"""
import argparse
import math
from pathlib import Path

import cv2
import numpy as np

BREITE, HOEHE, FPS = 640, 480, 30


def hand_laden(pfad: str, hoehe: int = 220):
    bild = cv2.imread(pfad)
    faktor = hoehe / bild.shape[0]
    return cv2.resize(bild, None, fx=faktor, fy=faktor, interpolation=cv2.INTER_AREA)


def einsetzen(flaeche, hand, mx, my, winkel=0.0):
    """Hand mit Mittelpunkt (mx, my) und Drehwinkel (Grad) auf die Fläche setzen."""
    h, w = hand.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), winkel, 1.0)
    m[:, 2] += (mx - w / 2, my - h / 2)
    maske = cv2.warpAffine(np.full((h, w), 255, np.uint8), m, (BREITE, HOEHE))
    gedreht = cv2.warpAffine(hand, m, (BREITE, HOEHE))
    bild = flaeche.copy()
    bild[maske > 0] = gedreht[maske > 0]
    return bild


def schreiben(pfad, bilder):
    out = cv2.VideoWriter(str(pfad), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (BREITE, HOEHE))
    for b in bilder:
        out.write(b)
    out.release()


p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
p.add_argument("--foto", default="testdaten/rps/paper/103.jpg")
p.add_argument("--ziel", default="testdaten/bewegt")
args = p.parse_args()

hand = hand_laden(args.foto)
wand = np.median(hand[:20].reshape(-1, 3), axis=0).astype(np.uint8)
flaeche = np.full((HOEHE, BREITE, 3), wand, np.uint8)
ziel = Path(args.ziel)
ziel.mkdir(parents=True, exist_ok=True)
ruhe = [einsetzen(flaeche, hand, 320, 240)] * 15          # halbe Sekunde stillhalten

# Wischen: 0,5 s Ruhe, 0,4 s Bewegung über 300 Pixel, 0,5 s Ruhe
weg = [180 + 300 * i / 11 for i in range(12)]
rechts = [einsetzen(flaeche, hand, x, 240) for x in weg]
schreiben(ziel / "wischen_rechts.mp4",
          [rechts[0]] * 15 + rechts + [rechts[-1]] * 15)
links = rechts[::-1]
schreiben(ziel / "wischen_links.mp4", [links[0]] * 15 + links + [links[-1]] * 15)

# Kreis: Radius 110 Pixel, eine Umdrehung in 1,5 s im Uhrzeigersinn (Bildkoordinaten)
kreis = [einsetzen(flaeche, hand, 320 + 110 * math.cos(2 * math.pi * i / 45),
                   240 + 110 * math.sin(2 * math.pi * i / 45)) for i in range(46)]
schreiben(ziel / "kreis.mp4", [kreis[0]] * 15 + kreis + [kreis[-1]] * 15)

# Drehen: von 0° auf 60° gegen den Uhrzeigersinn und zurück auf -60°, je 1 s
winkel = ([60 * i / 30 for i in range(31)] + [60 - 120 * i / 60 for i in range(61)])
schreiben(ziel / "drehen.mp4", ruhe + [einsetzen(flaeche, hand, 320, 240, w) for w in winkel])

for f in sorted(ziel.glob("*.mp4")):
    n = int(cv2.VideoCapture(str(f)).get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"{f}  {n} Bilder  {n / FPS:.1f} s")
