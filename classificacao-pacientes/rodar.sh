#!/usr/bin/env bash
# Mac e Linux: bash rodar.sh
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then
  echo "Python 3 nao encontrado. Instale em https://www.python.org/downloads/"
  exit 1
fi
python3 orquestrar.py
