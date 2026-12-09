# 订阅直链总表

- 生成时间：`2026-12-10 01:22 (+0800)`
- 仓库：`juzi1425/jushenghuainan`（分支 `main`）
- 所有链接均为 GitHub Raw 直链，不需要 token

## Surge 模块（推荐：只订阅这一个）

| 用途 | 链接 |
|---|---|
| 全量（分流 + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/all-in-one.sgmodule` |
| 仅去广告 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/adblock-only.sgmodule` |
| 仅分流 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/routing-only.sgmodule` |

## Surge 规则集（仅在你不使用模块、要手写引用时才需要）

| 分类 | DOMAIN-SET | RULE-SET |
|---|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/whitelist.list` | — |
| STUN 拦截（防 WebRTC 泄露） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/stun.list` | — |
| 去广告拦截 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/adblock.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/adblock.list` |
| AI 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/ai.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/ai.list` |
| 海外流媒体 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/streaming.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/streaming.list` |
| 游戏平台 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/game.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/game.list` |
| Apple 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/apple.list` | — |
| 海外通用 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/global.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/global.list` |
| 国内直连 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/cn.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/cn.list` |

## Mihomo / Clash rule-providers

```yaml
rule-providers:
  rh-whitelist: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/whitelist.yaml", path: ./ruleset/rh-whitelist.yaml }
  rh-stun: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/stun.yaml", path: ./ruleset/rh-stun.yaml }
  rh-adblock: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/adblock.yaml", path: ./ruleset/rh-adblock.yaml }
  rh-adblock-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/adblock.yaml", path: ./ruleset/rh-adblock-classical.yaml }
  rh-ai: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/ai.yaml", path: ./ruleset/rh-ai.yaml }
  rh-ai-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/ai.yaml", path: ./ruleset/rh-ai-classical.yaml }
  rh-streaming: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/streaming.yaml", path: ./ruleset/rh-streaming.yaml }
  rh-streaming-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/streaming.yaml", path: ./ruleset/rh-streaming-classical.yaml }
  rh-game: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/game.yaml", path: ./ruleset/rh-game.yaml }
  rh-game-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/game.yaml", path: ./ruleset/rh-game-classical.yaml }
  rh-apple: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/apple.yaml", path: ./ruleset/rh-apple.yaml }
  rh-global: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/global.yaml", path: ./ruleset/rh-global.yaml }
  rh-global-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/global.yaml", path: ./ruleset/rh-global-classical.yaml }
  rh-cn: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/cn.yaml", path: ./ruleset/rh-cn.yaml }
  rh-cn-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/cn.yaml", path: ./ruleset/rh-cn-classical.yaml }
```

## Quantumult X

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/whitelist.list` |
| STUN 拦截（防 WebRTC 泄露） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/stun.list` |
| 去广告拦截 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/adblock.list` |
| AI 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/ai.list` |
| 海外流媒体 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/streaming.list` |
| 游戏平台 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/game.list` |
| Apple 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/apple.list` |
| 海外通用 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/global.list` |
| 国内直连 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/cn.list` |

## Loon

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/whitelist.list` |
| STUN 拦截（防 WebRTC 泄露） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/stun.list` |
| 去广告拦截 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/adblock.list` |
| AI 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/ai.list` |
| 海外流媒体 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/streaming.list` |
| 游戏平台 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/game.list` |
| Apple 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/apple.list` |
| 海外通用 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/global.list` |
| 国内直连 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/cn.list` |

## Shadowrocket

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/whitelist.list` |
| STUN 拦截（防 WebRTC 泄露） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/stun.list` |
| 去广告拦截 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/adblock.list` |
| AI 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/ai.list` |
| 海外流媒体 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/streaming.list` |
| 游戏平台 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/game.list` |
| Apple 服务 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/apple.list` |
| 海外通用 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/global.list` |
| 国内直连 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/cn.list` |
