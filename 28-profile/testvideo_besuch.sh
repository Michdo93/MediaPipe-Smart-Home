#!/usr/bin/env bash
# Testvideo für Kapitel 28: je 1 s studio_portrait, pointing_up, portrait_smile.
set -e
cd "$(dirname "$0")/.."
S=testdaten/samples
F="scale=480:640:force_original_aspect_ratio=decrease,pad=480:640:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=10"
ffmpeg -v error -y -loop 1 -t 1 -i $S/studio_portrait.jpg -loop 1 -t 1 -i $S/pointing_up.jpg \
  -loop 1 -t 1 -i $S/portrait_smile.jpg \
  -filter_complex "[0:v]$F[a];[1:v]$F[b];[2:v]$F[c];[a][b][c]concat=n=3:v=1[v]" \
  -map "[v]" -pix_fmt yuv420p testdaten/bewegt/besuch.mp4
ls -l testdaten/bewegt/besuch.mp4 | awk '{print $NF, $5, "Bytes"}'
