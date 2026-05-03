#!/usr/bin/env bash
# Inicia o backend LinuxAI
set -e
cd "$(dirname "$0")"

echo "Instalando dependências…"
pip install -q -r requirements.txt

echo "Iniciando servidor em http://localhost:5000"
python app.py
