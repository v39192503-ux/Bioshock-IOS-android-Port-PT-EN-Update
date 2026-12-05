#!/usr/bin/env bash
set -euo pipefail

# Uso: ./build_patch_ptbr.sh original-64bit.apk original-32bit.apk [pasta-saida]
if [[ "$#" -lt 1 || "$#" -gt 3 ]]; then
  echo "Uso: $0 APK_ORIGINAL [APK_ORIGINAL_2] [PASTA_SAIDA]" >&2
  exit 2
fi

APK1="$1"
APK2=""
OUTDIR="out"
if [[ "$#" -ge 2 ]]; then APK2="$2"; fi
if [[ "$#" -eq 3 ]]; then OUTDIR="$3"; fi

python3 -m pip install -r requirements.txt
python3 patch_apk.py inspect "$APK1"
if [[ -n "$APK2" ]]; then
  python3 patch_apk.py inspect "$APK2"
  python3 patch_apk.py patch "$APK1" "$APK2" --outdir "$OUTDIR"
else
  python3 patch_apk.py patch "$APK1" --outdir "$OUTDIR"
fi

python3 tests/selftest.py "$APK1"
if [[ -n "$APK2" ]]; then python3 tests/selftest.py "$APK2"; fi
for apk in "$OUTDIR"/*.apk; do
  python3 patch_apk.py check-sig "$apk"
done
printf 'Build concluído em %s\n' "$OUTDIR"
