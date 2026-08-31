# Xueqiu CLI — Agent Guide (Codex / Cursor / Claude)

雪球 CLI。Agent 通过 Shell 调用，JSON 走 stdout。

## 前置

- CLI 已全局安装：`xueqiu`（`~/.local/bin`）
- Skills 在 `~/.codex/skills/`（`make install-skill` 同步）
- 写操作需登录：`xueqiu auth login`

## 命令速查

| 场景 | 常用命令 |
|------|----------|
| 行情 | `xueqiu quote` |
| 个股 | `xueqiu stock brief`、`xueqiu stock kline` |
| 市场 | `xueqiu market hot` |
| 发帖 | `xueqiu post create` |
| 自选 | `xueqiu watchlist` |
| 基金 | `xueqiu fund` |

## Agent 约定

- 查询加 `--format json`（全局选项，放在子命令前）：`xueqiu --format json quote SH600519`
- 写操作加 `--yes` 跳过确认（用户已明确要求时）
- 错误在 stderr；exit code：10=auth, 11=rate-limit, 12=api

## Skills

按需加载 `~/.codex/skills/` 下对应 skill：

- `xueqiu-usage` — 雪球行情/发帖
- `xueqiu-cli-init` — 安装/初始化

详细命令见 `agent-skills/` 目录。