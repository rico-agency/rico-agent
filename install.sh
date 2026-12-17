#!/bin/sh
# Makes the `rico` command available in the terminal (a link in ~/.local/bin).
set -e
dir="$(cd "$(dirname "$0")" && pwd)"
bin="$HOME/.local/bin"
mkdir -p "$bin"
if [ -e "$bin/rico" ] && [ "$(readlink "$bin/rico")" != "$dir/rico" ]; then
  echo "$bin/rico already exists and does not point to Rico: nothing done."
  exit 1
fi
ln -sf "$dir/rico" "$bin/rico"
chmod +x "$dir/rico"
case ":$PATH:" in
  *":$bin:"*) echo "OK: run \"rico install\" in a repository." ;;
  *) echo "Add to your ~/.zshrc or ~/.bashrc: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
