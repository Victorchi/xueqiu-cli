---
name: xueqiu-usage
slug: xueqiu-usage
version: 0.1.0
description: "雪球 CLI：行情、K线、财报、发帖、评论、自选股。Use when user mentions 雪球, Xueqiu, 股票行情, K线, 自选股, 雪球帖子, 发帖."
metadata:
  requires:
    bins: ["xueqiu"]
  cliHelp: "xueqiu --help"
---

# 雪球 CLI

通过 `xueqiu` 命令访问雪球平台——行情、K 线、财务、社区、自选股。

## 认证

```bash
xueqiu auth login           # 二维码扫码登录
xueqiu auth login --manual  # 手动粘贴 Cookie
xueqiu auth status          # 检查登录状态
xueqiu auth whoami          # 当前用户信息
xueqiu auth logout          # 退出登录
```

## 行情数据（部分不需要登录）

```bash
# 实时行情（快捷命令）
xueqiu quote SH600519
xueqiu quote AAPL --format json

# 股票详情
xueqiu stock quote SH600519
xueqiu stock kline SH600519 --period day --limit 30
xueqiu stock detail SH600519
xueqiu stock finance SH600519 --report income
xueqiu stock capital SH600519
xueqiu stock holders SH600519

# 大盘
xueqiu market indices
xueqiu market hot --format json

# 选股
xueqiu market screen --market a --pe-range 0,20 --pb-range 0,3

# 基金
xueqiu fund detail F000001
xueqiu fund nav F000001 --limit 30

# 搜索
xueqiu search "茅台" --type stock
```

## 自选股管理

```bash
xueqiu watchlist list --format json
xueqiu watchlist add SH600519
xueqiu watchlist remove SH600519
```

## 社区互动

```bash
# 热帖
xueqiu trending posts --limit 10
xueqiu trending topics

# 帖子
xueqiu post list --mine
xueqiu post view 123456789
xueqiu post create --content "今天的市场分析..." --stock SH600519 --yes
xueqiu post delete 123456789 --yes
xueqiu post repost 123456789 --content "值得关注"

# 评论
xueqiu comment list 123456789
xueqiu comment create --post 123456789 --content "分析得不错"
xueqiu comment delete 87654321 --yes

# 用户
xueqiu user profile 1234567890
xueqiu user posts 1234567890 --limit 10
```

## Agent 场景

```bash
# 帮用户做个股分析
xueqiu stock quote SH600519 --format json
xueqiu stock kline SH600519 --period day --limit 60 --format json
xueqiu stock finance SH600519 --report income --format json
xueqiu stock capital SH600519 --format json

# 发布投资笔记
xueqiu post create --content @investment-note.md --stock SH600519 --yes

# 做市场情绪调研
xueqiu trending posts --limit 20 --format json
xueqiu market hot --format json

# 监控自选股
xueqiu watchlist list --format json
```

## 管道组合

```bash
# 自选股全部行情
xueqiu watchlist list --format json | jq -r '.[].symbol' \
  | xargs -I{} xueqiu stock quote {} --format json

# 热门股票 K 线批量导出
xueqiu market hot --format json | jq -r '.[].symbol' \
  | xargs -I{} sh -c 'xueqiu stock kline {} --period day --limit 30 --format csv > {}.csv'
```

## 全局选项

```
--format json|table|csv|markdown   输出格式
--no-color                         关闭彩色
--debug                            HTTP 调试日志
--yes / -y                         跳过确认
--dry-run                          只解析不提交
```
