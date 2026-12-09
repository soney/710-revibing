#!/usr/bin/env bash
# Runs once when the Codespace is created.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Installing Python packages for PDF extraction ..."
python3 -m pip install --user --quiet -r requirements.txt

echo "Installing the Codex CLI ..."
npm install -g --silent @openai/codex

echo "Installing Tectonic (LaTeX) for CHI papers ..."
bash .devcontainer/install-tectonic.sh || echo "Tectonic install failed; run: bash .devcontainer/install-tectonic.sh"

# Point Codex at U-M GPT Toolkit if a key was provided as a Codespaces secret.
bin/revibe configure --quiet || true

# Greeting for every new terminal.
cat >> ~/.bashrc <<'BASHRC'

# --- revibe ---
if [ -z "${REVIBE_GREETED:-}" ]; then
  export REVIBE_GREETED=1
  echo "Revibing workspace. Run 'revibe' to see the steps and where each project stands."
  if [ -z "${UMGPT_API_KEY:-}" ] && ! grep -qs '^UMGPT_API_KEY=.' "${CODESPACE_VSCODE_FOLDER:-$PWD}/.env"; then
    echo "First, run 'revibe keys' to enter your U-M GPT Toolkit API key."
  fi
fi
BASHRC

echo "Done. Open a terminal and run: revibe"
