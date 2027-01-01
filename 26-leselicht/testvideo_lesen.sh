#!/usr/bin/env bash
# Testvideo für Kapitel 26: 6 s jemand im Sessel (Standbild), dann 12 s leerer Raum.
# Der leere Raum ist dasselbe Bild mit der Person unkenntlich weichgezeichnet und
# abgedunkelt – der Pose Landmarker findet darin niemanden.
set -e
cd "$(dirname "$0")/.."
B=testdaten/samples/seated_stretch.jpg
ffmpeg -v error -y -loop 1 -t 6 -i "$B" -loop 1 -t 12 -i "$B" -filter_complex \
  "[0:v]scale=640:-2,fps=25[a];[1:v]scale=640:-2,boxblur=40:5,eq=brightness=-0.3,fps=25[b];\
[a][b]concat=n=2:v=1[v]" -map "[v]" -pix_fmt yuv420p testdaten/bewegt/lesen.mp4
ls -l testdaten/bewegt/lesen.mp4 | awk '{print $NF, $5, "Bytes"}'
