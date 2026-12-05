#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="do-my-practical"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

INSTALL_AGENTS=false
INSTALL_CLAUDE=false

if [[ $# -eq 0 ]]; then
  INSTALL_AGENTS=true
  INSTALL_CLAUDE=true
else
  for arg in "$@"; do
    case "$arg" in
      --antigravity|--codex)
        INSTALL_AGENTS=true
        ;;
      --claude)
        INSTALL_CLAUDE=true
        ;;
      --all)
        INSTALL_AGENTS=true
        INSTALL_CLAUDE=true
        ;;
      -h|--help)
        echo "Usage: ./install.sh [--antigravity] [--codex] [--claude] [--all]"
        exit 0
        ;;
      *)
        echo "Unknown flag: $arg" >&2
        exit 1
        ;;
    esac
  done
fi

link_skill() {
  local target_dir="$1"
  mkdir -p "$target_dir"
  local dest="$target_dir/$SKILL_NAME"
  if [[ -L "$dest" || -e "$dest" ]]; then
    rm -rf "$dest"
  fi
  ln -s "$REPO_DIR" "$dest"
  echo "Linked $dest -> $REPO_DIR"
}

if [[ "$INSTALL_AGENTS" == true ]]; then
  link_skill "$HOME/.agents/skills"
fi

if [[ "$INSTALL_CLAUDE" == true ]]; then
  link_skill "$HOME/.claude/skills"
fi
