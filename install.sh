#!/usr/bin/env bash
set -euo pipefail

EXPLICIT_ID="${1:-}"
if [ -n "$EXPLICIT_ID" ] && ! [[ "$EXPLICIT_ID" =~ ^[a-p]{32}$ ]]; then
  echo "Erro: ID de extensão inválido ('$EXPLICIT_ID')."
  echo "Uso: ./install.sh [EXTENSION_ID]"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_HOST="$SCRIPT_DIR/native-host/droptape_host.py"
TEMPLATE="$SCRIPT_DIR/native-host/host_manifest.template.json"
PYTHON_BIN="$(command -v python3 || true)"

if [ -z "$PYTHON_BIN" ]; then
  echo "Erro: python3 não encontrado no PATH."
  exit 1
fi

if [ ! -f "$SRC_HOST" ]; then
  echo "Erro: $SRC_HOST não encontrado."
  exit 1
fi

# Instala o host em $HOME/.droptape/ (disco interno, sem espaços e sem bloqueio TCC de volume externo)
TARGET_DIR="$HOME/.droptape"
TARGET_HOST="$TARGET_DIR/droptape_host.py"
mkdir -p "$TARGET_DIR"
cp "$SRC_HOST" "$TARGET_HOST"

"$PYTHON_BIN" - "$TARGET_HOST" "$PYTHON_BIN" <<'PY'
import sys
host_path, py_bin = sys.argv[1], sys.argv[2]
with open(host_path, "r", encoding="utf-8") as f:
    lines = f.readlines()
if lines and lines[0].startswith("#!"):
    lines[0] = f"#!{py_bin}\n"
else:
    lines.insert(0, f"#!{py_bin}\n")
with open(host_path, "w", encoding="utf-8") as f:
    f.writelines(lines)
PY

chmod +x "$TARGET_HOST"
xattr -c "$TARGET_HOST" 2>/dev/null || true
pkill -f "\.droptape/droptape_host\.py" 2>/dev/null || true

# Detecta automaticamente todos os IDs do DropTape instalados nos perfis de navegadores Chromium
DETECTED_IDS="$("$PYTHON_BIN" - "$EXPLICIT_ID" <<'PY'
import json, os, re, sys

explicit = sys.argv[1].strip()
ids = set()
if explicit:
    ids.add(explicit)

roots = [
    os.path.expanduser("~/Library/Application Support/Google/Chrome"),
    os.path.expanduser("~/Library/Application Support/Chromium"),
    os.path.expanduser("~/Library/Application Support/BraveSoftware/Brave-Browser"),
    os.path.expanduser("~/Library/Application Support/Microsoft Edge"),
    os.path.expanduser("~/Library/Application Support/Arc/User Data"),
]

def scan_settings(settings_dict):
    if not isinstance(settings_dict, dict):
        return
    for eid, info in settings_dict.items():
        if not isinstance(eid, str) or not re.fullmatch(r"[a-p]{32}", eid):
            continue
        if not isinstance(info, dict):
            continue
        path = str(info.get("path", ""))
        manifest = info.get("manifest") or {}
        name = str(manifest.get("name", "")) if isinstance(manifest, dict) else ""
        if "DropTape" in path or name == "DropTape":
            ids.add(eid)

for base in roots:
    if not os.path.isdir(base):
        continue
    for dirpath, dirnames, filenames in os.walk(base):
        depth = dirpath[len(base):].count(os.sep)
        if depth > 2:
            dirnames[:] = []
            continue
        for fname in filenames:
            if fname not in ("Preferences", "Secure Preferences"):
                continue
            fpath = os.path.join(dirpath, fname)
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    data = json.load(f)
                scan_settings(data.get("extensions", {}).get("settings"))
            except Exception:
                pass

print("\n".join(sorted(ids)))
PY
)"

if [ -z "$DETECTED_IDS" ]; then
  echo "Erro: nenhum ID da extensão DropTape encontrado nos perfis do Chrome/Brave/Arc/Edge."
  echo "Carregue a pasta extension/ em chrome://extensions e rode ./install.sh novamente,"
  echo "ou informe o ID manualmente: ./install.sh <EXTENSION_ID>"
  exit 1
fi

MANIFEST_JSON="$("$PYTHON_BIN" - "$TEMPLATE" "$TARGET_HOST" "$DETECTED_IDS" <<'PY'
import json, sys
tpl_path, host_path, raw_ids = sys.argv[1], sys.argv[2], sys.argv[3]
with open(tpl_path, "r", encoding="utf-8") as f:
    data = json.load(f)
ids = [line.strip() for line in raw_ids.splitlines() if line.strip()]
data["path"] = host_path
data["allowed_origins"] = [f"chrome-extension://{eid}/" for eid in ids]
print(json.dumps(data, indent=2))
PY
)"

echo "✓ Host copiado para: $TARGET_HOST"
echo "✓ IDs autorizados:"
while IFS= read -r eid; do
  [ -n "$eid" ] && echo "  - $eid"
done <<< "$DETECTED_IDS"

CHROME_DIR="$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts"
mkdir -p "$CHROME_DIR"
printf '%s\n' "$MANIFEST_JSON" > "$CHROME_DIR/com.droptape.host.json"
echo "✓ Manifesto gravado para Google Chrome: $CHROME_DIR/com.droptape.host.json"

OTHER_BROWSERS=(
  "$HOME/Library/Application Support/Chromium/NativeMessagingHosts"
  "$HOME/Library/Application Support/BraveSoftware/Brave-Browser/NativeMessagingHosts"
  "$HOME/Library/Application Support/Microsoft Edge/NativeMessagingHosts"
  "$HOME/Library/Application Support/Arc/User Data/NativeMessagingHosts"
)

for dir in "${OTHER_BROWSERS[@]}"; do
  parent_dir="$(dirname "$dir")"
  if [ -d "$parent_dir" ]; then
    mkdir -p "$dir"
    printf '%s\n' "$MANIFEST_JSON" > "$dir/com.droptape.host.json"
    echo "✓ Manifesto gravado também em: $dir/com.droptape.host.json"
  fi
done

echo ""
echo "Verificando dependências:"
if command -v yt-dlp >/dev/null 2>&1; then
  echo "  ✓ yt-dlp: $(command -v yt-dlp) ($(yt-dlp --no-update --version))"
else
  echo "  ! yt-dlp não encontrado no PATH. Instale com: brew install yt-dlp"
fi

if command -v ffmpeg >/dev/null 2>&1; then
  echo "  ✓ ffmpeg: $(command -v ffmpeg)"
else
  echo "  ! ffmpeg não encontrado no PATH. Instale com: brew install ffmpeg"
fi

echo ""
echo "Pronto! Abra o popup do DropTape no navegador."
