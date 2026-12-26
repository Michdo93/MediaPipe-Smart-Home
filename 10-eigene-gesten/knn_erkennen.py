"""Eigene Gesten mit dem k-NN-Modell erkennen (Kapitel 10).

  python3 10-eigene-gesten/knn_erkennen.py --quelle 0
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zeichnen  # noqa: E402
from mpsmarthome import gestenklassifikator as gk  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--modell", default="models/eigene_gesten_knn.npz")
p.add_argument("--mindestens", type=float, default=0.6, help="Anteil gleicher Nachbarn")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

klassifikator = gk.Klassifikator.laden(args.modell)
quelle = quellen.oeffnen(args.quelle, args.breite, args.hoehe)
modus = "bild" if isinstance(quelle, quellen.OrdnerQuelle) else "video"
with quelle, aufgaben.haende(modus, anzahl=1) as erkenner:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        mp_bild = aufgaben.mp_bild(bild.bgr)
        r = (erkenner.detect(mp_bild) if modus == "bild"
             else erkenner.detect_for_video(mp_bild, bild.zeit_ms))
        if r.hand_landmarks:
            h, w = bild.bgr.shape[:2]
            m = gk.merkmale(r.hand_landmarks[0], w, h, r.handedness[0][0].category_name)
            geste, anteil = klassifikator.vorhersagen(m)
            if anteil < args.mindestens:
                geste = "unsicher"
            print(f"Bild {bild.nummer:3d}: {geste:9s} {anteil:.1f}")
            zeichnen.haende(bild.bgr, r, beschriften=False)
            zeichnen.text(bild.bgr, f"{geste} {anteil:.1f}")
        if not cli.fenster(args, "Eigene Gesten", bild.bgr):
            break
    cli.aufraeumen(args)
