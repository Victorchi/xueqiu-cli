# Xueqiu CLI

雪球命令行工具。Agent 通过 Shell 调用命令，通过 SKILL.md 发现能力。

## 安装

```bash
pipx install xueqiu-cli
# 或开发模式
make install
```

安装后获得命令：`xueqiu`。

## 快速开始

```bash
xueqiu auth login             # 扫码登录
xueqiu quote SH600519         # 实时行情
xueqiu stock kline SH600519   # K 线
xueqiu market hot             # 热门股票
xueqiu post create --content "市场分析" --stock SH600519    # 发帖
xueqiu watchlist add SH600519 # 加自选
```

## 全局选项

```
--format json|table|csv|markdown   输出格式
--no-color                         关闭彩色
--debug                            HTTP 调试日志（自动脱敏）
--yes / -y                         跳过确认
--dry-run                          只解析不提交
```

## Agent 集成

Skills 见 `agent-skills/` 目录，安装：

```bash
make install          # CLI + 同步 skills 到 Cursor / Claude / Codex
# 或仅同步 skills
make install-skill
```

Skills 会安装到 `~/.cursor/skills/`、`~/.claude/skills/`、`~/.codex/skills/`。安装后重启 Agent 客户端。

## 项目结构

```
src/xueqiu_cli/
├── core/           # 基础设施
│   ├── auth.py     # 认证框架
│   ├── client.py   # HTTP client 基类
│   ├── config.py   # 配置管理
│   ├── errors.py   # 错误类型
│   ├── rate_limiter.py  # 令牌桶限速
│   └── render.py   # TTY 感知输出
├── client.py       # 雪球 HTTP 客户端
├── symbols.py      # 股票代码规范化
├── api/            # API 端点
└── commands/       # CLI 命令组
```

## License

MIT