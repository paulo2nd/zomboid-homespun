#!/bin/sh
# IMPORTANTE: workshop.txt guarda id=3850315912 (item publicado). Sem ele o upload cria um item NOVO na Steam.
# Monta a pasta de upload em ~/Zomboid/Workshop/Homespun a partir do projeto.
# Uso: sh workshop/build_workshop.sh   (depois: menu principal do jogo > Workshop > Homespun > upload)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$HOME/Zomboid/Workshop/Homespun"
mkdir -p "$DEST/Contents/mods"
rm -rf "$DEST/Contents/mods/Homespun"
cp -R "$ROOT/Homespun" "$DEST/Contents/mods/Homespun"
find "$DEST/Contents/mods/Homespun" -name ".DS_Store" -delete
cp "$ROOT/workshop/workshop.txt" "$DEST/workshop.txt"
[ -f "$ROOT/workshop/preview.png" ] && cp "$ROOT/workshop/preview.png" "$DEST/preview.png" || echo "AVISO: falta workshop/preview.png (256x256)"
for f in poster.png icon.png; do [ -f "$ROOT/Homespun/42/$f" ] || echo "AVISO: falta Homespun/42/$f"; done
echo "Pronto: $DEST"
