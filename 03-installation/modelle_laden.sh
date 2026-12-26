#!/usr/bin/env bash
# Alle Modelle des Buchs nach models/ laden (Kapitel 3).
# Aufruf: bash 03-installation/modelle_laden.sh
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p models
python3 -m mpsmarthome.modelle | while read -r url ziel; do
  if [ -s "$ziel" ]; then
    echo "vorhanden: $ziel"
  else
    echo "lade:      $ziel"
    curl -fsSL -o "$ziel" "$url"
  fi
done
