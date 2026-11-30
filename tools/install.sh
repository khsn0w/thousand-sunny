#!/bin/sh
# Install (or update) Thousand Sunny into the Herdr app's home.
#
#   tools/install.sh                 copy the layout, its theme and its mod
#   tools/install.sh --integrations  also plug in the activity hook (Claude Code) and plugin (OpenCode)
#   tools/install.sh --remove-integrations  unplug them (the layout stays installed)
#   tools/install.sh --quiet         no output (used by the repo's local Claude Code hook)
#
# The repo is the only source: the copy in the Herdr home is real files (Herdr loads images and
# hot-reloads mods only from real paths inside its home, not through symlinks), refreshed by this
# script. Don't edit the installed copy; edit the repo and run this again.
# HERDR_APP_HOME picks another Herdr home (default ~/.config/herdr-app).
set -eu

REPO=$(cd "$(dirname "$0")/.." && pwd)
DEST=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}
QUIET=0
INTEGRATIONS=0
for a in "$@"; do
  case "$a" in
    --quiet) QUIET=1 ;;
    --integrations) INTEGRATIONS=1 ;;
    --remove-integrations) INTEGRATIONS=-1 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done
say() { [ "$QUIET" = 1 ] || echo "$@"; }

[ -d "$DEST" ] || { echo "Herdr home not found: $DEST (start the Herdr app once first)" >&2; exit 1; }
mkdir -p "$DEST/mods" "$DEST/layouts" "$DEST/themes"

# the mod: an exact copy (rsync only rewrites what changed, so Herdr reloads once)
[ -L "$DEST/mods/thousand-sunny" ] && rm -f "$DEST/mods/thousand-sunny"
rsync -a --delete --exclude '.DS_Store' "$REPO/mods/thousand-sunny/" "$DEST/mods/thousand-sunny/"
for f in layouts/Thousand-Sunny.json layouts/Thousand-Sunny.png themes/Thousand-Sunny.json; do
  [ -L "$DEST/$f" ] && rm -f "$DEST/$f" # a symlink left by an older setup
  rsync -a "$REPO/$f" "$DEST/$f"
done
# the immersive mode used to be a second layout: now it is a mode of this one
rm -f "$DEST/layouts/Thousand-Sunny-Immersion.json" "$DEST/layouts/Thousand-Sunny-Immersion.png" "$DEST/layouts/.state/Thousand-Sunny-Immersion.json"
# your own poster images (art/posters, git-ignored): browsers often save WebP, which Herdr can't show,
# so convert those to PNG (macOS sips), then list them so the board knows which exist
for f in "$DEST/mods/thousand-sunny/art/posters/"*; do
  case "$(file -b "$f" 2>/dev/null)" in *Web/P*) sips -s format png "$f" --out "$f" >/dev/null 2>&1 || true ;; esac
done
# your own poster images (art/posters, git-ignored): list them so the board knows which exist
( cd "$DEST/mods/thousand-sunny/art/posters" 2>/dev/null && ls *.png *.jpg 2>/dev/null | sed 's/.*/"&"/' | paste -sd, - | sed 's/^/[/; s/$/]/' > index.json; [ -s index.json ] && [ "$(cat index.json)" != '[]' ] || echo '[]' > index.json ) || true
say "Thousand Sunny installed in $DEST"

if [ "$INTEGRATIONS" = 1 ]; then
  # Claude Code: link the hook and register it in ~/.claude/settings.json (backed up first)
  mkdir -p "$HOME/.claude/hooks"
  ln -sfn "$REPO/integrations/claude-code/sunny-activity.py" "$HOME/.claude/hooks/sunny-activity.py"
  say "Claude Code hook linked: ~/.claude/hooks/sunny-activity.py"
  python3 "$REPO/tools/claude_hooks.py" add
  # OpenCode: plugins in ~/.config/opencode/plugins load by themselves
  if [ -d "$HOME/.config/opencode" ]; then
    mkdir -p "$HOME/.config/opencode/plugins"
    ln -sfn "$REPO/integrations/opencode/sunny-activity.js" "$HOME/.config/opencode/plugins/sunny-activity.js"
    say "OpenCode plugin linked: ~/.config/opencode/plugins/sunny-activity.js"
  fi
fi

if [ "$INTEGRATIONS" = -1 ]; then
  python3 "$REPO/tools/claude_hooks.py" remove
  rm -f "$HOME/.claude/hooks/sunny-activity.py" "$HOME/.config/opencode/plugins/sunny-activity.js"
  say "Activity hook and plugin unplugged (what they wrote stays in ~/.local/state/thousand-sunny)"
fi
