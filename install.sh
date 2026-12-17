#!/bin/sh
# Rend la commande `rico` disponible dans le terminal (lien dans ~/.local/bin).
set -e
dir="$(cd "$(dirname "$0")" && pwd)"
bin="$HOME/.local/bin"
mkdir -p "$bin"
if [ -e "$bin/rico" ] && [ "$(readlink "$bin/rico")" != "$dir/rico" ]; then
  echo "$bin/rico existe déjà et ne pointe pas vers Rico : rien n'est fait."
  exit 1
fi
ln -sf "$dir/rico" "$bin/rico"
chmod +x "$dir/rico"
case ":$PATH:" in
  *":$bin:"*) echo "OK : tape « rico init » dans un dépôt." ;;
  *) echo "Ajoute à ton ~/.zshrc : export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
