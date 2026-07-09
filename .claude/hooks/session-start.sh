#!/bin/bash
set -euo pipefail

# Only run in remote (Claude Code on the web) environment
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

echo "==> Configurando ferramentas de conexão com Termux..."

# Install SSH client and connection tools
apt-get update -qq
apt-get install -y -qq \
  openssh-client \
  sshpass \
  netcat-openbsd \
  rsync \
  2>/dev/null || true

echo "==> Ferramentas instaladas com sucesso!"
echo "==> Para conectar ao Termux, use: ssh -p 8022 <usuario>@<ip-do-dispositivo>"
