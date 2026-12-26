"""Landmarken in ein OpenCV-Bild zeichnen (ab Kapitel 6)."""
from __future__ import annotations

import cv2
from mediapipe.tasks.python import vision

HAND = [(c.start, c.end) for c in vision.HandLandmarksConnections.HAND_CONNECTIONS]
POSE = [(c.start, c.end) for c in vision.PoseLandmarksConnections.POSE_LANDMARKS]
FINGERSPITZEN = (4, 8, 12, 16, 20)


def punkte(landmarken, breite: int, hoehe: int):
    return [(int(p.x * breite), int(p.y * hoehe)) for p in landmarken]


def skelett(bgr, landmarken, verbindungen, farbe=(255, 200, 0), spitzen=()):
    h, w = bgr.shape[:2]
    pts = punkte(landmarken, w, h)
    dicke = max(1, w // 300)
    for a, b in verbindungen:
        cv2.line(bgr, pts[a], pts[b], farbe, dicke, cv2.LINE_AA)
    for i, p in enumerate(pts):
        r = dicke * 3 if i in spitzen else dicke * 2
        cv2.circle(bgr, p, r, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(bgr, p, r, farbe, 1, cv2.LINE_AA)
    return pts


def haende(bgr, ergebnis, beschriften: bool = True):
    """Alle Hände eines HandLandmarker- oder GestureRecognizer-Ergebnisses zeichnen."""
    for i, hand in enumerate(ergebnis.hand_landmarks):
        pts = skelett(bgr, hand, HAND, spitzen=FINGERSPITZEN)
        if beschriften and ergebnis.handedness:
            seite = ergebnis.handedness[i][0]
            text = f"{seite.category_name} {seite.score:.2f}"
            x, y = pts[0]
            cv2.putText(bgr, text, (x - 30, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(bgr, text, (x - 30, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (255, 255, 255), 1, cv2.LINE_AA)
    return bgr


def pose(bgr, ergebnis, farbe=(0, 200, 255)):
    for person in ergebnis.pose_landmarks:
        skelett(bgr, person, POSE, farbe)
    return bgr


def text(bgr, zeile: str, nr: int = 0, farbe=(255, 255, 255)):
    y = 28 + 26 * nr
    schrift = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(bgr, zeile, (10, y), schrift, 0.7, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(bgr, zeile, (10, y), schrift, 0.7, farbe, 1, cv2.LINE_AA)
