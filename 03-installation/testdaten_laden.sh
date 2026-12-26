#!/usr/bin/env bash
# Testmaterial für die Beispiele ohne Kamera nach testdaten/ laden (Kapitel 3).
#  - rps: Handfotos (rps_data_sample) (Stein, Papier, Schere, keine Geste) aus dem
#    MediaPipe-Model-Maker-Tutorial (Kapitel 6–10)
#  - vtest.avi: Fußgänger-Video aus den OpenCV-Beispielen (Kapitel 16 und 19)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p testdaten
if [ ! -d testdaten/rps ]; then
  curl -fsSL -o testdaten/rps_data_sample.zip \
    https://storage.googleapis.com/mediapipe-tasks/gesture_recognizer/rps_data_sample.zip
  (cd testdaten && unzip -q rps_data_sample.zip && mv rps_data_sample rps \
     && rm rps_data_sample.zip)
fi
[ -s testdaten/vtest.avi ] || curl -fsSL -o testdaten/vtest.avi \
  https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/vtest.avi
ls testdaten
