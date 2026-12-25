# 订阅直链总表

- 生成时间：`2026-12-25 17:39 (+0800)`
- 仓库：`juzi1425/jushenghuainan`（分支 `main`）
- 所有链接均为 GitHub Raw 直链，不需要 token

## Surge 模块（推荐：只订阅这一个）

| 用途 | 链接 |
|---|---|
| 全量（分流 + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/all-in-one.sgmodule` |
| 仅拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/adblock-only.sgmodule` |
| 仅分流 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/routing-only.sgmodule` |

## Surge 规则集（仅在你不使用模块、要手写引用时才需要）

| 分类 | DOMAIN-SET | RULE-SET |
|---|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/whitelist.list` | — |
| 拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/block.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/block.list` |
| 海外代理 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/proxy.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/proxy.list` |
| 直连（Apple + 国内） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/direct.list` | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/ruleset/direct.list` |

## Mihomo / Clash rule-providers

```yaml
rule-providers:
  rh-whitelist: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/whitelist.yaml", path: ./ruleset/rh-whitelist.yaml }
  rh-block: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/block.yaml", path: ./ruleset/rh-block.yaml }
  rh-block-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/block.yaml", path: ./ruleset/rh-block-classical.yaml }
  rh-proxy: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/proxy.yaml", path: ./ruleset/rh-proxy.yaml }
  rh-proxy-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/proxy.yaml", path: ./ruleset/rh-proxy-classical.yaml }
  rh-direct: { type: http, behavior: domain, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/domain/direct.yaml", path: ./ruleset/rh-direct.yaml }
  rh-direct-classical: { type: http, behavior: classical, format: yaml, interval: 86400,
    url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/mihomo/classical/direct.yaml", path: ./ruleset/rh-direct-classical.yaml }
```

## Quantumult X

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/whitelist.list` |
| 拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/block.list` |
| 海外代理 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/proxy.list` |
| 直连（Apple + 国内） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/direct.list` |

## Loon

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/whitelist.list` |
| 拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/block.list` |
| 海外代理 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/proxy.list` |
| 直连（Apple + 国内） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/direct.list` |

## Shadowrocket

| 分类 | 链接 |
|---|---|
| 个人白名单 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/whitelist.list` |
| 拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/block.list` |
| 海外代理 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/proxy.list` |
| 直连（Apple + 国内） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/direct.list` |
