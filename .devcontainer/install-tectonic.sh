#!/usr/bin/env bash
# Installs Tectonic, a self-contained LaTeX engine, so `revibe write` and
# `revibe pdf` can compile CHI papers (ACM acmart template) without a full
# TeX Live install. Then compiles the CHI 2027 template once, which downloads
# and caches the LaTeX packages and fonts it needs (this is the slow part).
#
# Runs from post-create.sh; safe to run again by hand.
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v tectonic >/dev/null 2>&1; then
  tmp="$(mktemp -d)"
  # Official installer: downloads the tectonic binary into the current directory.
  (cd "$tmp" && curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh)
  if sudo -n true 2>/dev/null; then
    sudo mv "$tmp/tectonic" /usr/local/bin/tectonic
  else
    mkdir -p "$HOME/.local/bin"
    mv "$tmp/tectonic" "$HOME/.local/bin/tectonic"
    export PATH="$HOME/.local/bin:$PATH"
  fi
  rm -rf "$tmp"
fi
echo "Tectonic $(tectonic --version 2>/dev/null | head -1 || echo '?') installed."

echo "Compiling the CHI 2027 template once to cache LaTeX packages ..."
warm="$(mktemp -d)"
cp -r chi2027/template/. "$warm/"
if (cd "$warm" && tectonic main.tex >/dev/null 2>&1); then
  echo "The CHI 2027 template compiles."
else
  echo "The CHI 2027 template did not compile yet; 'revibe pdf' will show the errors."
fi
rm -rf "$warm"
