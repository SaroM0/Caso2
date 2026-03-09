#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Uso: $0 <login1> <login2>"
  exit 1
fi

LOGIN1="$1"
LOGIN2="$2"
OUT="caso1_${LOGIN1}_${LOGIN2}.zip"

rm -f "$OUT"
zip -r "$OUT" \
  src \
  scripts \
  data \
  report \
  README.md \
  Simulador

echo "Zip generado: $OUT"
