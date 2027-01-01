"""pose_lite oder pose_full? Treffer und Rechenzeit auf Fotos und Video (Kapitel 13)."""
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
args = p.parse_args()
cli.logging_einrichten(args.verbose)

for quelle_name, modus, n in (("testdaten/samples", "bild", None),
                              ("testdaten/vtest.avi", "video", 300)):
    for modell in ("pose_lite", "pose_full"):
        treffer, zeiten, bilder = 0, [], 0
        with quellen.oeffnen(quelle_name) as quelle, \
                aufgaben.pose(modus, modell=modell) as erkenner:
            for bild in quellen.begrenzt(quelle, n):
                t = time.perf_counter()
                mp_b = aufgaben.mp_bild(bild.bgr)
                r = (erkenner.detect(mp_b) if modus == "bild"
                     else erkenner.detect_for_video(mp_b, bild.zeit_ms))
                zeiten.append((time.perf_counter() - t) * 1000)
                bilder += 1
                treffer += bool(r.pose_landmarks)
        print(f"{Path(quelle_name).name:12s} {modell:10s} Pose in {treffer:3d} von "
              f"{bilder:3d} Bildern, {statistics.median(zeiten):6.1f} ms (Median)")
