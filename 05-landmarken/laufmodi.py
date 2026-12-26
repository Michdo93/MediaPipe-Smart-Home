"""Die drei Laufmodi IMAGE, VIDEO und LIVE_STREAM auf demselben Video vergleichen
(Kapitel 5). Gezählt werden erkannte Personen und die Rechenzeit je Bild."""
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=200)
p.add_argument("--modell", default="pose_lite", choices=["pose_lite", "pose_full"])
args = p.parse_args()
cli.logging_einrichten(args.verbose)


def auswerten(name, treffer, zeiten, n):
    mittel = sum(zeiten) / len(zeiten) * 1000
    print(f"{name:12s} {n:4d} Bilder  Person in {treffer:4d} Bildern  "
          f"{mittel:5.1f} ms je Bild")


# IMAGE: jedes Bild für sich, ohne Verfolgung von Bild zu Bild
with aufgaben.pose("bild", modell=args.modell) as erkenner, \
        quellen.oeffnen(args.quelle) as quelle:
    treffer, zeiten, n = 0, [], 0
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        t = time.perf_counter()
        r = erkenner.detect(aufgaben.mp_bild(bild.bgr))
        zeiten.append(time.perf_counter() - t)
        treffer += bool(r.pose_landmarks)
        n += 1
    auswerten("IMAGE", treffer, zeiten, n)

# VIDEO: mit Zeitstempel; die Person wird verfolgt statt jedes Mal neu gesucht
with aufgaben.pose("video", modell=args.modell) as erkenner, \
        quellen.oeffnen(args.quelle) as quelle:
    treffer, zeiten, n = 0, [], 0
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        t = time.perf_counter()
        r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        zeiten.append(time.perf_counter() - t)
        treffer += bool(r.pose_landmarks)
        n += 1
    auswerten("VIDEO", treffer, zeiten, n)

# LIVE_STREAM: detect_async() kehrt sofort zurück, das Ergebnis kommt im Rückruf.
# Ist der Erkenner noch beschäftigt, verwirft MediaPipe neue Bilder.
ergebnisse = []
fertig = threading.Event()


def rueckruf(ergebnis, bild, zeit_ms):
    ergebnisse.append(bool(ergebnis.pose_landmarks))


with aufgaben.pose("live", modell=args.modell, rueckruf=rueckruf) as erkenner, \
        quellen.oeffnen(args.quelle) as quelle:
    n = 0
    start = time.perf_counter()
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        erkenner.detect_async(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
        n += 1
        time.sleep(1 / 30)          # wie eine Kamera mit 30 Bildern/s
    time.sleep(0.5)
    dauer = time.perf_counter() - start
print(f"{'LIVE_STREAM':12s} {n:4d} Bilder  {len(ergebnisse)} ausgewertet, "
      f"Person in {sum(ergebnisse):4d}  ({dauer:.1f} s)")
