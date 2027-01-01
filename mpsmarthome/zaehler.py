"""Wiederholungen zählen: Schritte, Kniebeugen, Armheben (Kapitel 15 und 29)."""
from __future__ import annotations


class Wiederholungen:
    """Zählt, wie oft ein Signal erst über `hoch` und dann unter `tief` geht.

    Zwei Schwellen statt einer (Hysterese) verhindern, dass ein Signal, das um eine
    Grenze zittert, mehrfach zählt. `min_ms` ist die kürzeste Dauer einer Wiederholung.
    Bei `fallend=True` beginnt eine Wiederholung unten (z. B. Kniewinkel bei Kniebeugen).
    """

    def __init__(self, hoch: float, tief: float, min_ms: int = 0, fallend: bool = False):
        assert hoch > tief
        self.hoch, self.tief, self.min_ms, self.fallend = hoch, tief, min_ms, fallend
        self.anzahl = 0
        self._oben = False
        self._seit = None

    def __call__(self, wert: float, zeit_ms: int) -> bool:
        """Neuen Wert verarbeiten; True, wenn damit eine Wiederholung fertig ist."""
        if self.fallend:
            wert = -wert
            hoch, tief = -self.tief, -self.hoch
        else:
            hoch, tief = self.hoch, self.tief
        if not self._oben and wert > hoch:
            self._oben, self._seit = True, zeit_ms
        elif self._oben and wert < tief:
            self._oben = False
            if zeit_ms - self._seit >= self.min_ms:
                self.anzahl += 1
                return True
        return False
