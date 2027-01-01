"""Auf eine Lampe zeigen: Strahl aus Arm oder Zeigefinger, getroffene Zone (Kapitel 25)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, cli, quellen, zeigen, zonen  # noqa: E402

p = cli.parser(__doc__.splitlines()[0])
p.set_defaults(quelle="testdaten/samples")
p.add_argument("--lampen", default="25-zeigen/lampen.yaml")
args = p.parse_args()
cli.logging_einrichten(args.verbose)

lampen = zonen.laden(args.lampen)


def beschreiben(name, art, start, richtung, w, h):
    treffer = zeigen.ziel(start, richtung, lampen, w, h)
    lampe = f"{treffer.name} ({treffer.item})" if treffer else "keine Lampe"
    print(f"{name:20s} {art:12s} ({richtung[0]:+.2f}, {richtung[1]:+.2f}) -> {lampe}")


with quellen.oeffnen(args.quelle) as quelle, aufgaben.pose("bild") as pose, \
        aufgaben.haende("bild", anzahl=2) as haende:
    for bild in quellen.begrenzt(quelle, args.max_bilder):
        h, w = bild.bgr.shape[:2]
        name = Path(bild.name).name
        gefunden = False
        # 1. Zeigefinger (genauer, wenn die Hand groß genug im Bild ist)
        for hand in haende.detect(aufgaben.mp_bild(bild.bgr)).hand_landmarks:
            s = zeigen.zeigefinger(hand, w, h)
            if s:
                beschreiben(name, "Zeigefinger", *s, w, h)
                gefunden = True
        if gefunden:
            continue
        # 2. gestreckter Arm (auch aus der Entfernung)
        r = pose.detect(aufgaben.mp_bild(bild.bgr))
        arm = r.pose_landmarks and zeigen.zeigearm(r.pose_landmarks[0],
                                                   r.pose_world_landmarks[0])
        if arm:
            beschreiben(name, f"Arm {arm}", *zeigen.strahl(r.pose_landmarks[0], arm), w, h)
        else:
            print(f"{name:20s} zeigt nicht")
