#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"
case "${1:-zahlen}" in
  zahlen)
    "${PYTHON:-python3}" -B pruefen.py
    node optik/ansichten.mjs
    "${PYTHON:-python3}" -B grafiktest.py ;;
  lean) "${LEAN:-lean}" quellen/Rotation.lean ;;
  *) echo 'bash pruefen.sh [zahlen|lean]' >&2; exit 2 ;;
esac
