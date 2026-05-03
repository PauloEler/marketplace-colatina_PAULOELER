#!/usr/bin/env bash
# Instala dependências e inicia o LinuxAI
set -e
cd "$(dirname "$0")"

echo "Instalando dependências…"
pip install -q -r requirements.txt

if [[ -z "$ANTHROPIC_API_KEY" ]]; then
  echo ""
  echo "AVISO: ANTHROPIC_API_KEY não definida."
  echo "       A IA não funcionará sem ela."
  echo "       Export: export ANTHROPIC_API_KEY=sk-ant-..."
  echo ""
fi

echo "Iniciando LinuxAI…"
python main.py
