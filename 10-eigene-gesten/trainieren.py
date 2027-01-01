"""Eigenes Gestenmodell mit dem MediaPipe Model Maker trainieren (Kapitel 10).

Erwartet einen Ordner mit einem Unterordner je Geste und einem Unterordner „none“ für
Bilder ohne eine der Gesten. Ergebnis: models/eigene_gesten.task

Model Maker braucht eine eigene venv mit Python 3.11 (siehe Kapitel 10):
  .venv-mm/bin/python 10-eigene-gesten/trainieren.py testdaten/rps
"""
import argparse
import shutil
from pathlib import Path

from mediapipe_model_maker import gesture_recognizer as gr

p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
p.add_argument("ordner", help="Bilder, ein Unterordner je Geste plus none/")
p.add_argument("--epochen", type=int, default=10)
p.add_argument("--ziel", default="models/eigene_gesten.task")
args = p.parse_args()

daten = gr.Dataset.from_folder(
    dirname=args.ordner,
    hparams=gr.HandDataPreprocessingParams(min_detection_confidence=0.5))
training, rest = daten.split(0.8)
pruefung, test = rest.split(0.5)
print(f"Bilder mit Hand: {daten.size}  Training {training.size}, "
      f"Prüfung {pruefung.size}, Test {test.size}")
print(f"Gesten: {daten.label_names}")

optionen = gr.GestureRecognizerOptions(
    hparams=gr.HParams(epochs=args.epochen, export_dir="output/modellbau", shuffle=True),
    model_options=gr.ModelOptions(dropout_rate=0.1))
modell = gr.GestureRecognizer.create(train_data=training, validation_data=pruefung,
                                     options=optionen)
verlust, genauigkeit = modell.evaluate(test, batch_size=1)
print(f"Test: Verlust {verlust:.3f}, Genauigkeit {genauigkeit:.1%}")
modell.export_model()
Path(args.ziel).parent.mkdir(exist_ok=True)
shutil.copy("output/modellbau/gesture_recognizer.task", args.ziel)
print("Modell gespeichert:", args.ziel)
