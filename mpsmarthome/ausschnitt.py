"""Personen ausschneiden und vergrößern (wie in Kapitel 19, als Baustein für Kapitel 15)."""
import cv2


def ausschnitt(bgr, box, rand=0.25, hoehe=256):
    """Rahmen um `rand` vergrößern, ausschneiden und auf `hoehe` Pixel skalieren.
    Liefert den Ausschnitt und das Feld (x0, y0, Breite, Höhe) im Gesamtbild."""
    h, w = bgr.shape[:2]
    dx, dy = int(box.width * rand), int(box.height * rand)
    x0, y0 = max(0, box.origin_x - dx), max(0, box.origin_y - dy)
    x1 = min(w, box.origin_x + box.width + dx)
    y1 = min(h, box.origin_y + box.height + dy)
    teil = bgr[y0:y1, x0:x1]
    faktor = hoehe / teil.shape[0]
    teil = cv2.resize(teil, None, fx=faktor, fy=faktor, interpolation=cv2.INTER_CUBIC)
    return teil, (x0, y0, x1 - x0, y1 - y0)
