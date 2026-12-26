"""Mehrere Personen gleichzeitig: wie viele Posen findet der Pose Landmarker? (Kapitel 19)

Vergleicht num_poses = 1, 2 und 4 auf derselben Quelle: Zahl der gefundenen Posen je Bild
und Rechenzeit.
"""
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/vtest.avi", max_bilder=300)
args = p.parse_args()
cli.logging_einrichten(args.verbose)

for anzahl in (1, 2, 4):
    verteilung, zeiten = Counter(), []
    with quellen.oeffnen(args.quelle) as quelle, \
            aufgaben.pose("video", anzahl=anzahl) as erkenner:
        for bild in quellen.begrenzt(quelle, args.max_bilder):
            t = time.perf_counter()
            r = erkenner.detect_for_video(aufgaben.mp_bild(bild.bgr),
                                          bild.zeit_ms)
            zeiten.append((time.perf_counter() - t) * 1000)
            verteilung[len(r.pose_landmarks)] += 1
    teile = "  ".join(f"{k}:{verteilung[k]:3d}" for k in range(anzahl + 1))
    ms = statistics.median(zeiten)
    print(f"num_poses={anzahl}: {teile}   {ms:5.1f} ms je Bild")
