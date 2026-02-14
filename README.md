# dcbot

一个面向扩展设计的 Discord Bot（Python），用于持续检测代码仓库变动并推送到 Discord。

## 核心特性

- Slash Commands 管理订阅：
  - `/subscribe_repo provider owner repo branch`
  - `/unsubscribe_repo provider owner repo branch`
  - `/list_repos`
- Provider 插件化：当前内置 `github`，后续可扩展 `gitlab/bitbucket`。
- Detector 与 Dispatcher 解耦：
  - `ChangeDetector` 负责“检测变化”
  - `DiscordChangeDispatcher` 负责“通知展示”
- 存储层抽象：
  - `StateStore` 接口
  - `JsonStateStore` 实现（可替换成 SQLite/Postgres/Redis）

## 架构

```text
bot/
  config.py
  main.py
  discord_bot.py
  models.py
  providers/
    base.py                # Provider 抽象
    github.py              # GitHub 实现
    registry.py            # Provider 注册中心
  services/
    state_store.py         # 状态存储抽象
    subscriptions.py       # JsonStateStore
    change_detector.py     # 检测编排
    dispatcher.py          # Discord 推送
```

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m bot.main
```

## 环境变量

- `DISCORD_TOKEN`
- `DISCORD_GUILD_ID`
- `GITHUB_TOKEN` (可选)
- `POLL_INTERVAL_SECONDS` (默认 60)
- `STATE_FILE` (默认 `state/subscriptions.json`)
- `LOG_LEVEL` (默认 `INFO`)

## 如何扩展（重点）

### 1. 新增 Provider（如 GitLab）

1) 新建 `bot/providers/gitlab.py`
2) 实现 `ChangeProvider` 的两个方法：
- `fetch_latest_sha`
- `build_change`
3) 在 `setup_hook` 中 `registry.register(...)`

### 2. 更换存储后端

1) 新建类实现 `StateStore`
2) 在 `RepoWatcherBot` 中替换 `JsonStateStore`

### 3. 增加通知渠道

可以新增 dispatcher（如 webhook、飞书、邮件），由 bot 在变化后做多路分发。
