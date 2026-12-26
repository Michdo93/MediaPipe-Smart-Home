"""Mehrere Kameras in einem Programm: ein Thread und ein Erkenner je Kamera (Kapitel 19).

  python3 19-mehrere/mehrere_kameras.py wohnzimmer=0 flur=rtsp://kamera-flur/stream1

Jede Kamera bekommt ihren eigenen Hand Landmarker; die Ergebnisse landen mit dem
Kameranamen in einer gemeinsamen Warteschlange.
"""
import queue
import sys
import threading
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("kameras", nargs="+", help="name=quelle")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

ergebnisse: "queue.Queue[tuple]" = queue.Queue()


def kamera(name: str, ziel: str):
    with quellen.oeffnen(ziel) as quelle, aufgaben.haende("video", anzahl=2) as erkenner:
        for bild in quellen.begrenzt(quelle, args.max_bilder):
            r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr),
                                          bild.zeit_ms)
            ergebnisse.put((name, bild.nummer, len(r.hand_landmarks)))
    ergebnisse.put((name, None, None))   # Kamera fertig


faeden = []
for angabe in args.kameras:
    name, ziel = angabe.split("=", 1)
    f = threading.Thread(target=kamera, args=(name, ziel), daemon=True)
    f.start()
    faeden.append(f)

start = time.monotonic()
bilder, haende, offen = Counter(), Counter(), len(faeden)
while offen:
    name, nummer, anzahl = ergebnisse.get()
    if nummer is None:
        offen -= 1
        continue
    bilder[name] += 1
    haende[name] += anzahl
dauer = time.monotonic() - start
for name in bilder:
    print(f"{name:12s} {bilder[name]:4d} Bilder, {haende[name]:4d} Hände, "
          f"{bilder[name] / dauer:5.1f} Bilder/s")
print(f"gesamt {sum(bilder.values())} Bilder in {dauer:.1f} s")
