#!/usr/bin/env bash
# Cloud Agent install step for xueqiu-cli.
# Idempotent: safe to run repeatedly and against cached/snapshotted state.
set -euo pipefail

# 1. Ensure `uv` (Python package/tool manager) is available.
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
# uv installs to ~/.local/bin (already on PATH via ~/.profile, but be explicit).
export PATH="$HOME/.local/bin:$PATH"

# 2. Install the `xueqiu` CLI globally and sync agent skills.
#    `make install` = `uv tool install --force .` + skill symlinks (idempotent).
make install

# 3. Smoke check so a broken install fails setup loudly.
xueqiu --version
