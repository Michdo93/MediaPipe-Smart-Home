"""Bausteine des Gestenschalters (Kapitel 24), auch für den Dauerbetrieb (Kapitel 30)."""
import logging

from . import handformen

log = logging.getLogger("schalter")


def offen(r, form, groesse) -> bool:
    """Offene Hand: Open_Palm laut Gesture Recognizer oder mindestens vier gestreckte
    Finger nach Kapitel 7 (der Recognizer liefert bei manchen Hand-Ansichten 'None')."""
    if not r.hand_landmarks:
        return False
    if form == "Open_Palm":
        return True
    h, w = groesse[:2]
    return len(handformen.gestreckt(handformen.pixel(r.hand_landmarks[0], w, h))) >= 4


async def ausfuehren(oh, regel: dict, name: str) -> None:
    """Eine Zeile aus dem Profil ausführen: fester Befehl oder relativer Schritt."""
    item = regel["item"]
    if "schritt" in regel:
        alt = await oh.zustand(item)
        try:
            wert = float(alt)
        except (TypeError, ValueError):
            wert = 0.0                              # NULL/UNDEF: bei 0 beginnen
        neu = wert + regel["schritt"]
        if item.endswith("Lautstaerke"):
            neu = min(100, max(0, neu))
        elif item.endswith("Kanal"):
            neu = max(1, neu)                       # Sender beginnen bei 1
        befehl = str(int(neu))
    else:
        befehl = regel["befehl"]
    ok = await oh.senden(item, befehl, immer=True)
    log.info("%-12s -> %s %s%s", name, item, befehl, "" if ok else " (nicht gesendet)")
    await oh.setzen("iMediaPipe_Letzte_Geste", name)
