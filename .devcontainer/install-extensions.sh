#!/usr/bin/env bash
# Installs the VS Code extensions bundled in .devcontainer/extensions/*.vsix,
# which are not on the Marketplace, so devcontainer.json cannot list them by ID.
#
#   save-files-as-zip.vsix  built from https://github.com/soney/saz-pp (commit ef5ccd0)
#                           with `npm ci && npm run gen-vsix`. Right-click files or
#                           folders in the Explorer -> "Download as Zip".
#
# Runs on every attach (postAttachCommand); skips extensions already installed.
cd "$(dirname "$0")"

# Prefer the `code` CLI of the attached VS Code; fall back to the VS Code server binary.
clis=()
if command -v code >/dev/null 2>&1 && [ -n "${VSCODE_IPC_HOOK_CLI:-}" ]; then
  clis+=("code")
fi
for c in /vscode/bin/*/*/bin/code-server /vscode/bin/*/bin/code-server \
         "$HOME"/.vscode-remote/bin/*/bin/code-server "$HOME"/.vscode-server/bin/*/bin/code-server; do
  [ -x "$c" ] && clis+=("$c")
done
if [ ${#clis[@]} -eq 0 ]; then
  echo "install-extensions: no VS Code CLI found; skipping."
  exit 0
fi

for vsix in extensions/*.vsix; do
  [ -e "$vsix" ] || continue
  id=$(unzip -p "$vsix" extension/package.json 2>/dev/null \
       | python3 -c 'import json,sys; p=json.load(sys.stdin); print(p["publisher"]+"."+p["name"])' 2>/dev/null)
  for cli in "${clis[@]}"; do
    if [ -n "$id" ] && "$cli" --list-extensions 2>/dev/null | grep -qix "$id"; then
      break
    fi
    if "$cli" --install-extension "$PWD/$vsix" --force >/dev/null 2>&1; then
      echo "Installed $(basename "$vsix")"
      break
    fi
  done
done
exit 0
