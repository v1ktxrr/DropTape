#!/usr/bin/env bash
set -euo pipefail

OS_NAME="$(uname -s)"
TARGETS=()

if [ "$OS_NAME" = "Darwin" ]; then
  TARGETS=(
    "$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts/com.droptape.host.json"
    "$HOME/Library/Application Support/Chromium/NativeMessagingHosts/com.droptape.host.json"
    "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/NativeMessagingHosts/com.droptape.host.json"
    "$HOME/Library/Application Support/Microsoft Edge/NativeMessagingHosts/com.droptape.host.json"
    "$HOME/Library/Application Support/Arc/User Data/NativeMessagingHosts/com.droptape.host.json"
    "$HOME/Library/Application Support/Vivaldi/NativeMessagingHosts/com.droptape.host.json"
  )
elif [ "$OS_NAME" = "Linux" ]; then
  XDG_CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
  TARGETS=(
    "$XDG_CFG/google-chrome/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/google-chrome-beta/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/chromium/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/BraveSoftware/Brave-Browser/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/microsoft-edge/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/vivaldi/NativeMessagingHosts/com.droptape.host.json"
    "$XDG_CFG/opera/NativeMessagingHosts/com.droptape.host.json"
  )
else
  echo "Sistema não suportado por uninstall.sh: $OS_NAME (no Windows use uninstall.bat)."
  exit 1
fi

pkill -f "\.droptape/droptape_host\.py" 2>/dev/null || true

removed=0
for file in "${TARGETS[@]}"; do
  if [ -f "$file" ]; then
    rm -f "$file"
    echo "✓ Removido: $file"
    removed=$((removed + 1))
  fi
done

if [ -f "$HOME/.droptape/droptape_host.py" ]; then
  rm -f "$HOME/.droptape/droptape_host.py"
  rmdir "$HOME/.droptape" 2>/dev/null || true
  echo "✓ Removido: $HOME/.droptape/droptape_host.py"
  removed=$((removed + 1))
fi

if [ "$removed" -eq 0 ]; then
  echo "Nenhum manifesto do DropTape encontrado."
else
  echo "Desinstalação concluída."
fi
