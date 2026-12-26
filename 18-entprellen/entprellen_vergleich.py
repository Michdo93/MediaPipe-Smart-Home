"""Wie viele Ereignisse entstehen mit und ohne Entprellen? (Kapitel 18)

Zählt die Finger auf allen Bildern einer Quelle und vergleicht: jede Änderung melden
gegenüber erst nach n gleichen Bildern in Folge melden (Bestaetigung).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, entprellen, handformen, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/rps")
p.add_argument("-n", type=int, nargs="+", default=[1, 2, 3, 5])
args = p.parse_args()
cli.logging_einrichten(args.verbose)

werte = []
quelle = quellen.oeffnen(args.quelle)
with quelle, aufgaben.haende("bild", anzahl=1) as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        r = erkenner.detect(aufgaben.mp_bild(bild.bgr))
        if r.hand_landmarks:
            h, w = bild.bgr.shape[:2]
            punkte = handformen.pixel(r.hand_landmarks[0], w, h)
            werte.append(len(handformen.gestreckt(punkte)))
        else:
            werte.append(None)

print(f"{len(werte)} Bilder, {sum(v is None for v in werte)} ohne Hand")
for n in args.n:
    b = entprellen.Bestaetigung(n)
    meldungen = [(i, v) for i, w in enumerate(werte) if (v := b(w)) is not None]
    folge = " ".join(str(v) for _, v in meldungen[:14])
    mehr = " …" if len(meldungen) > 14 else ""
    print(f"n = {n}: {len(meldungen):3d} Meldungen   {folge}{mehr}")
