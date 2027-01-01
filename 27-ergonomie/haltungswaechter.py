"""Ergonomie-Wächter am Schreibtisch: zu nah, zu tief gebeugt, zu lange (Kapitel 27).

Die Webcam über dem Monitor sieht das Gesicht. In den ersten `--eichen` Sekunden wird
die normale Haltung gemessen (Nicken und Gesichtsbreite). Danach gilt als vorgebeugt,
wer den Kopf um mehr als `--nicken` Grad senkt oder dessen Gesicht um mehr als
`--naeher` Prozent breiter erscheint. Nach `--dauer` Sekunden gibt es einen Hinweis.
"""
import asyncio
import logging
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, config, kopf, quellen  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402

log = logging.getLogger("ergonomie")


def messen(r):
    """(Nicken in Grad, Gesichtsbreite als Anteil der Bildbreite) oder None."""
    if not r.face_landmarks:
        return None
    _, nicken, _ = kopf.kopfwinkel(r.facial_transformation_matrixes[0])
    xs = [p.x for p in r.face_landmarks[0]]
    return nicken, max(xs) - min(xs)


async def main(args):
    eichung, basis = [], None
    haltung, seit, gewarnt = None, 0, False
    async with OpenHAB.aus_config(config.laden()) as oh:
        with quellen.oeffnen(args.quelle) as quelle, \
                aufgaben.gesichtspunkte("video", blendshapes=False) as erkenner:
            for bild in quellen.begrenzt(quelle, args.max_bilder):
                r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
                m = messen(r)
                if m is None:
                    continue
                if basis is None:                      # 1. Eichen
                    eichung.append(m)
                    if bild.zeit_ms >= args.eichen * 1000:
                        basis = tuple(statistics.median(x) for x in zip(*eichung))
                        log.info("geeicht: Nicken %+.1f°, Gesichtsbreite %.3f", *basis)
                    continue
                nicken, breite = m                     # 2. Vergleichen
                vor = (basis[0] - nicken > args.nicken or
                       breite > basis[1] * (1 + args.naeher / 100))
                jetzt = "vorgebeugt" if vor else "aufrecht"
                if jetzt != haltung:
                    haltung, seit, gewarnt = jetzt, bild.zeit_ms, False
                    log.info("%5.1f s: %s (Nicken %+.1f°, Breite %.3f)",
                             bild.zeit_ms / 1000, jetzt, nicken, breite)
                    await oh.setzen("iIoT_Schreibtisch_Haltung", jetzt)
                    await oh.setzen("iIoT_Schreibtisch_Krumm", 0)
                dauer = (bild.zeit_ms - seit) / 1000
                if haltung == "vorgebeugt" and not gewarnt and dauer >= args.dauer:
                    gewarnt = True
                    await oh.setzen("iIoT_Schreibtisch_Krumm", round(dauer / 60, 1))
                    log.info("%5.1f s: seit %.0f s vorgebeugt -> Hinweis",
                             bild.zeit_ms / 1000, dauer)


p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/bewegt/vorbeugen.mp4")
p.add_argument("--eichen", type=float, default=2.0, help="Sekunden für die Normalhaltung")
p.add_argument("--nicken", type=float, default=12.0, help="Grad tiefer als normal")
p.add_argument("--naeher", type=float, default=15.0, help="Prozent breiteres Gesicht")
p.add_argument("--dauer", type=float, default=600.0, help="Sekunden bis zum Hinweis")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(main(args))
