#!/usr/bin/env bash
set -euo pipefail

EXPLICIT_ID="${1:-}"
if [ -n "$EXPLICIT_ID" ] && ! [[ "$EXPLICIT_ID" =~ ^[a-p]{32}$ ]]; then
  echo "Erro: ID de extensão inválido ('$EXPLICIT_ID')."
  echo "Uso: ./install.sh [EXTENSION_ID]"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALLER="$SCRIPT_DIR/native-host/installer.py"
PYTHON_BIN="$(command -v python3 || true)"

if [ -z "$PYTHON_BIN" ]; then
  echo "Erro: python3 não encontrado no PATH."
  exit 1
fi

if [ ! -f "$INSTALLER" ]; then
  echo "Erro: $INSTALLER não encontrado."
  exit 1
fi

ARGS=(install --python-bin "$PYTHON_BIN")
if [ -n "$EXPLICIT_ID" ]; then
  ARGS+=(--extension-id "$EXPLICIT_ID")
fi

exec "$PYTHON_BIN" "$INSTALLER" "${ARGS[@]}"
