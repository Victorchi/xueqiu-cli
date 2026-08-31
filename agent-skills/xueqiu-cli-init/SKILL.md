---
name: xueqiu-cli-init
slug: xueqiu-cli-init
version: 0.1.0
description: "Install and initialize xueqiu-cli: CLI install, auth login, AI skill sync for Cursor/Claude/Codex. Use when user asks to install/setup/init xueqiu CLI, 雪球 CLI, 安装, 初始化."
metadata:
  requires:
    bins: []
  cliHelp: "xueqiu --help"
---

# xueqiu-cli-init — Install & Onboard

Guide the user through **install → login → skill sync → verify**. Run commands yourself; pause only when browser QR login needs the user.

> Platform command: `xueqiu` (雪球). Config dir: `~/.xueqiu-cli/`.

## 1. Assess current state

Run in parallel where possible:

```bash
command -v xueqiu && xueqiu --version || echo "xueqiu: missing"
command -v uv && uv --version || echo "uv: missing"
ls ~/.cursor/skills/xueqiu-usage ~/.claude/skills/xueqiu-usage ~/.codex/skills/xueqiu-usage 2>/dev/null || echo "skills: not synced"
xueqiu auth status 2>/dev/null || true
```

**Decision:**

| Condition | Next step |
|-----------|-----------|
| `xueqiu` missing | §2 Install CLI |
| CLI ok, not logged in | §3 Login |
| CLI ok, skills missing | §4 Sync skills |
| All ok | §5 Verify only |

## 2. Install CLI

Pick **one** path:

### A. From git repo (developers — recommended)

```bash
cd ~/advance/advancex/xueqiu-cli   # or your clone path
make install    # CLI + skill symlinks
```

### B. uv tool only

```bash
uv tool install "git+ssh://git@<your-git-host>/<org>/xueqiu-cli.git"
# or local path:
uv tool install --force ~/advance/advancex/xueqiu-cli
```

### C. pipx

```bash
pipx install xueqiu-cli
```

### PATH fix (if commands not found)

```bash
grep -q '.local/bin' ~/.zshrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

## 3. Login (user action for QR)

```bash
xueqiu auth login    # 雪球扫码
```

Manual cookie fallback:

```bash
xueqiu auth login --manual
```

After login:

```bash
xueqiu auth status && xueqiu auth whoami
```

## 4. Sync AI Skills

Required after install path B/C. Also run after upgrades.

```bash
# from git checkout:
make install-skill
```

Skills synced to `~/.cursor/skills/`, `~/.claude/skills/`, `~/.codex/skills/`:

| Skill | Purpose |
|-------|---------|
| `xueqiu-cli-init` | This onboarding guide |
| `xueqiu-usage` | 雪球 CLI commands |

**Tell the user:** restart Cursor / Claude Code / Codex after skill sync.

## 5. Verify (smoke test)

```bash
xueqiu --version
xueqiu auth status
xueqiu quote SH600519 --format json
ls ~/.codex/skills/xueqiu-usage/SKILL.md
```

## 6. Report to user

```markdown
## xueqiu-cli 初始化完成

- **CLI 版本:** <xueqiu --version output>
- **雪球:** <auth status>
- **Skills:** xueqiu-usage → ~/.cursor/skills/ & ~/.codex/skills/

### 下一步
- 查行情：直接说「查茅台行情」
- 升级：`make install`
```

## 7. Upgrade (existing users)

```bash
# Git checkout
cd ~/advance/advancex/xueqiu-cli && git pull && make install
```

## Agent rules

1. **Execute commands** — do not only print instructions unless the user prefers manual steps.
2. **Never commit** credentials or cookies to git.
3. **Use `--format json`** for machine-readable queries; **`--yes`** for write ops after user confirms.
4. Write operations (post, comment) require explicit user confirmation unless `--yes` is given.