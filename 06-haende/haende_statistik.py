"""Wie zuverlässig findet der Hand Landmarker Hände? Auswertung eines Bilderordners
(Kapitel 6): Trefferquote, Sicherheit, Handgröße und Rechenzeit je Unterordner."""
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("ordner", nargs="?", default="testdaten/rps")
p.add_argument("--sicherheit", type=float, default=0.5, help="Schwelle des Detektors")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

print(f"{'Ordner':10s} {'Bilder':>6} {'gefunden':>9} {'Sicherheit':>10} "
      f"{'Handbreite':>10} {'ms':>5}")
with aufgaben.haende("bild", anzahl=1, min_sicherheit=args.sicherheit) as erkenner:
    for unter in sorted(Path(args.ordner).iterdir()):
        if not unter.is_dir():
            continue
        gefunden, sicher, breiten, zeiten, n = 0, [], [], [], 0
        for bild in quellen.OrdnerQuelle(str(unter)):
            t = time.perf_counter()
            r = erkenner.detect(aufgaben.mp_bild(bild.bgr))
            zeiten.append((time.perf_counter() - t) * 1000)
            n += 1
            if r.hand_landmarks:
                gefunden += 1
                sicher.append(r.handedness[0][0].score)
                xs = [q.x for q in r.hand_landmarks[0]]
                breiten.append((max(xs) - min(xs)) * bild.bgr.shape[1])
        print(f"{unter.name:10s} {n:6d} {gefunden:5d} ({100 * gefunden / n:3.0f} %)"
              f" {statistics.mean(sicher):10.2f} {statistics.median(breiten):7.0f} px"
              f" {statistics.mean(zeiten):5.1f}")
