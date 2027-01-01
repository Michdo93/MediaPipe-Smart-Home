#!/usr/bin/env bash
# Trockenübung für Kapitel 29: abwechselnd 1 s stehen (pose.jpg) und 1 s mit stark
# gebeugten Knien (seated_stretch.jpg), dreimal, zum Schluss stehen. Keine echten
# Kniebeugen – aber dieselbe Folge von Kniewinkeln, die der Zähler erwartet.
set -e
cd "$(dirname "$0")/.."
S=testdaten/samples
F="scale=480:640:force_original_aspect_ratio=decrease,pad=480:640:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=10"
EIN=""; FIL=""; N=0
for b in pose seated_stretch pose seated_stretch pose seated_stretch pose; do
  EIN="$EIN -loop 1 -t 1 -i $S/$b.jpg"; FIL="$FIL[$N:v]$F[v$N];"; N=$((N+1))
done
KETTE=$(for i in $(seq 0 $((N-1))); do printf "[v%d]" "$i"; done)
ffmpeg -v error -y $EIN -filter_complex "${FIL}${KETTE}concat=n=$N:v=1[v]" \
  -map "[v]" -pix_fmt yuv420p testdaten/bewegt/kniebeugen.mp4
ls -l testdaten/bewegt/kniebeugen.mp4 | awk '{print $NF, $5, "Bytes"}'
