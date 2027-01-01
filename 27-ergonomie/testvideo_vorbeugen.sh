#!/usr/bin/env bash
# Testvideo für Kapitel 27: 4 s aufrecht, dann 6 s "vorgebeugt" – simuliert durch einen
# um 30 % vergrößerten Ausschnitt (das Gesicht kommt der Kamera näher), dann 3 s aufrecht.
set -e
cd "$(dirname "$0")/.."
B=testdaten/samples/studio_portrait.jpg
ffmpeg -v error -y -loop 1 -t 4 -i "$B" -loop 1 -t 6 -i "$B" -loop 1 -t 3 -i "$B" \
  -filter_complex "[0:v]scale=480:388,setsar=1,fps=25[a];\
[1:v]crop=iw/1.3:ih/1.3:(iw-iw/1.3)/2:(ih-ih/1.3)/2.5,scale=480:388,setsar=1,fps=25[b];\
[2:v]scale=480:388,setsar=1,fps=25[c];[a][b][c]concat=n=3:v=1[v]" \
  -map "[v]" -pix_fmt yuv420p testdaten/bewegt/vorbeugen.mp4
ls -l testdaten/bewegt/vorbeugen.mp4 | awk '{print $NF, $5, "Bytes"}'
