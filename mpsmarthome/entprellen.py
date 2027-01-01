"""Aus wackeligen Einzelergebnissen verlässliche Ereignisse machen (Kapitel 18)."""
from __future__ import annotations

from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class Bestaetigung(Generic[T]):
    """Meldet einen Wert erst, wenn er n Bilder in Folge gleich war – und dann nur einmal.

    Fällt die Hand kurz aus dem Bild (Wert None), zählt das als Unterbrechung.
    """

    def __init__(self, n: int = 3):
        self.n = n
        self.kandidat: Optional[T] = None
        self.zaehler = 0
        self.gemeldet: Optional[T] = None

    def __call__(self, wert: Optional[T]) -> Optional[T]:
        if wert != self.kandidat:
            self.kandidat, self.zaehler = wert, 0
        self.zaehler += 1
        if self.zaehler == self.n and wert is not None and wert != self.gemeldet:
            self.gemeldet = wert
            return wert
        if wert is None and self.zaehler >= self.n:
            self.gemeldet = None     # Hand lange weg: dieselbe Geste wieder erlaubt
        return None


class Hysterese:
    """Schalter für Messwerte: EIN ab obere Schwelle, AUS erst unter untere Schwelle."""

    def __init__(self, ein: float, aus: float):
        assert aus < ein
        self.ein, self.aus = ein, aus
        self.zustand = False

    def __call__(self, wert: float) -> bool:
        if not self.zustand and wert >= self.ein:
            self.zustand = True
        elif self.zustand and wert <= self.aus:
            self.zustand = False
        return self.zustand


class Totband:
    """Stufenlose Werte (Dimmer, Lautstärke): einen neuen Wert erst melden, wenn er
    sich um mindestens `schritt` vom zuletzt gemeldeten unterscheidet (Kapitel 9)."""

    def __init__(self, schritt: float):
        self.schritt = schritt
        self.gemeldet = None

    def __call__(self, wert: float):
        if self.gemeldet is None or abs(wert - self.gemeldet) >= self.schritt:
            self.gemeldet = wert
            return wert
        return None
