# 订阅直链总表

- 生成时间：`2027-01-01 09:50 (+0800)`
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

## Pipe（.pmod 子模块）

| 用途 | 模块链接 | sha256 |
|---|---|---|
| 全量（分流 + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/RuleHub.pmod` | `5850b9d757eae2885377c0ca5e6870f53beb5b995dcab0a5430a52974cba454d` |
| 仅拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/RuleHub-Adblock.pmod` | `55478c19403666d5442b3f6e3d69a615397550e2c0a70809ae52b7ed3248dcb8` |
| 仅分流 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/RuleHub-Routing.pmod` | `93892b02de0107dc8c47881ed4ea760c57e0083b1aab4bbf06d14eb0d2a14bfd` |

Pipe 的 JSON5 profile 不能单独运行，需要一个顶层 `.pmod` 来使用它。在顶层模块里（profile 与模块放在同一目录；下面以全量为例，换文件名与 sha 即可用另两个）：

```js
// @pipe-pmod 1
import profile from "./<你的profile>.json5" with { type: "profile" };
import ruleHub from "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/RuleHub.pmod" with { type: "pmod", sha256: "5850b9d757eae2885377c0ca5e6870f53beb5b995dcab0a5430a52974cba454d" };

export default {
  meta: { name: "My Pipe" },
  configure(ctx) {
    ctx.use(ruleHub);
    ctx.use(profile);
  },
};
```

三个子模块互斥，只装一个。默认 `proxy_policy=Proxy`；代理组不叫 Proxy 时在模块设置里改。

## Reka（远程 Rule Pool）

| 用途 | 链接 |
|---|---|
| 全量（分流 + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub.yaml` |
| 仅拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub-Adblock.yaml` |
| 仅分流 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub-Routing.yaml` |

Reka → Profiles → Rule Pool → `+` → Attach Rule Pool → Remote，粘贴对应链接，添加后启用。
规则池不含 MATCH（兜底交给主配置）；`proxy` 是插槽（slot），挂载时自动绑定到代理组，`direct` / `reject` 为内置目标。规则集从 `dist/surge/domainset/*.list`（domain）和 `dist/surge/ruleset/*.list`（classical）读取，按 `update_interval` 自动更新；池里只有规则，不含节点。
⚠️ 规则池默认是 `default` 优先级，排在 profile 自己的规则之后（管线：highest → 本配置/拖拽 → default → lowest → MATCH）。如果 profile 自己已有 `IP-CIDR,100.64.0.0/10,DIRECT` 这类规则，会先命中；要像 Surge 模块一样置顶，请把 Rule Pool 设为 highest 或改用 .rkmod 模块。

## Reka（.rkmod 模块）

| 用途 | 链接 |
|---|---|
| 全量（分流 + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub.rkmod` |
| 仅拦截（STUN + 去广告） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub-Adblock.rkmod` |
| 仅分流 | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/RuleHub-Routing.rkmod` |

Reka → Modules → 添加模块 → 从 URL 安装（先显示“预览模块”，再点“安装并启用”）。模块必须带 `kind: module`；模块规则会优先于主配置规则。
模块参数可以改四个策略目标：默认 白名单=`direct`、拦截=`reject`、代理=`Proxy`、直连=`direct`；代理组不叫 `Proxy` 时在模块参数里改。
Rule Pool 与 .rkmod 模块二选一（同一用途别同时启用，否则规则重复）。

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
