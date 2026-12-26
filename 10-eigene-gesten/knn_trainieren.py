"""Eigene Gesten ohne TensorFlow lernen: k-NN auf Hand-Landmarken (Kapitel 10).

  python3 10-eigene-gesten/knn_trainieren.py testdaten/rps
Erzeugt models/eigene_gesten_knn.npz und gibt die Genauigkeit auf Testbildern aus.
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, gestenklassifikator as gk, quellen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.add_argument("ordner", nargs="?", default="testdaten/rps")
p.add_argument("-k", type=int, default=5)
p.add_argument("--ziel", default="models/eigene_gesten_knn.npz")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

with aufgaben.haende("bild", anzahl=1) as erkenner:
    x, y, _ = gk.aus_ordner(erkenner, args.ordner, aufgaben, quellen)
print(f"Bilder mit Hand: {len(y)}  je Geste: {dict(sorted(Counter(y).items()))}")

lern, test = gk.aufteilen(len(y))
modell = gk.Klassifikator(args.k).lernen(x[lern], [y[i] for i in lern])
treffer = 0
verwechslung = Counter()
for i in test:
    geste, _ = modell.vorhersagen(x[i])
    treffer += geste == y[i]
    verwechslung[(y[i], geste)] += 1
print(f"Training {len(lern)}, Test {len(test)}: Genauigkeit {treffer / len(test):.1%}")
gesten = sorted(set(y))
print("tatsächlich \\ erkannt " + "".join(f"{g:>9s}" for g in gesten))
for g in gesten:
    print(f"{g:21s} " + "".join(f"{verwechslung[(g, h)]:9d}" for h in gesten))

# Für den Einsatz mit allen Bildern lernen und speichern
gk.Klassifikator(args.k).lernen(x, y).speichern(args.ziel)
print("gespeichert:", args.ziel)
