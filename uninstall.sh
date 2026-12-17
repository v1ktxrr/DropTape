#!/usr/bin/env bash
set -euo pipefail

TARGETS=(
  "$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts/com.droptape.host.json"
  "$HOME/Library/Application Support/Chromium/NativeMessagingHosts/com.droptape.host.json"
  "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/NativeMessagingHosts/com.droptape.host.json"
  "$HOME/Library/Application Support/Microsoft Edge/NativeMessagingHosts/com.droptape.host.json"
  "$HOME/Library/Application Support/Arc/User Data/NativeMessagingHosts/com.droptape.host.json"
)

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
