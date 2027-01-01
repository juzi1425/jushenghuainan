# rule-hub · 手机分流与去广告规则仓库

一个**只放规则**的仓库：不存节点、不存 MITM 证书、不存脚本和重写。
每天自动拉取上游 → 清洗去重 → 应用白名单 → 编译成 Surge / Pipe / Reka / Mihomo / Quantumult X / Loon / Shadowrocket 七套产物。

---

# 🚀 Surge 导入链接（先看这里）

| 你要什么 | 复制到 Surge |
|---|---|
| **模板配置**（自带全套规则，导入后只要贴节点） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/templates/manual-select.conf` |
| **全量模块**（给已有配置的人用；策略组不叫 `Proxy` 时需改 1 个参数） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/all-in-one.sgmodule` |
| **仅拦截模块**（去广告 + STUN，白名单默认直连；默认无需自定义策略组） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/adblock-only.sgmodule` |
| **仅分流模块**（需确认策略组名） | `https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/routing-only.sgmodule` |

> 表里的链接是代码文本，不能直接点，请复制后粘贴到 Surge。

---

## 方式 A：导入模板配置（最简单，规则已内置）

**适合**：你还没有现成的 Surge 配置，只想贴节点就能用。

1. **导入配置**
   Surge → 配置 → 右上 `+` → **从 URL 下载** → 粘贴：

   ```
   https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/templates/manual-select.conf
   ```

2. **填自己的节点**
   打开刚导入的配置（编辑），找到 `[Proxy]` 段，**删掉 `PLACEHOLDER` 那一行**，
   换成你自己的节点（一行一个，格式见文件里的示例）。

3. **选中这个配置** → 完成

模板与全量模块使用相同的 7 条远程规则引用。模板另外自带 `LAN`、`GEOIP,CN`、`FINAL` 三条本地兜底；
全量模块不添加这些规则，模块没命中时继续匹配你主配置里的规则。
**不需要再装模块**；如果同时装了全量模块，同一批规则会被加载两遍，别两个都用。

**生效顺序**（自上而下，先命中先返回）：

```
白名单 → 拦截（STUN + 去广告）→ 海外代理 → 直连（Apple + 国内）
→ LAN → GEOIP,CN → FINAL(Proxy)
```

## 方式 B：不用模板，只用你自己的配置（只装拦截模块）

**适合**：你已经有自己的配置和策略组，不想动。

Surge → 模块 → `+` → **从 URL 安装** → 粘贴：

```
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/adblock-only.sgmodule
```

**为什么不会报错**：默认使用 `DIRECT` 和 `REJECT` 两个**内置策略**，无需自定义策略组。

⚠️ 三个要知道的点：

1. 模块规则优先于主配置的普通规则（模块的 `[Rule]` 会被插到规则表最顶端）
2. 它**不只是去广告**：`block` 分类 = STUN + 去广告，所以 `stun.miwifi.com`、`stun.chat.bilibili.com` 也会被拦
3. 白名单里的 6 条（`.cnzz.com`、`.mmstat.com`、`.shouji.sogou.com`、`.pinyin.sogou.com` 等）命中后默认 **DIRECT**；
   即使你主配置里给它们写了别的策略，也轮不到那条

## 方式 C：用自己的配置 + 全量规则

如果主配置里已有名为 `Proxy` 的策略或策略组，**无需修改**；
否则把 `proxy_policy` 改成你实际使用的名称（例如 `Proxies`、`🚀 节点选择`）。「仅分流」模块同理。

装好全量模块 → Surge 里点开它 → 参数 → 修改 `proxy_policy`。

另外三个参数 `whitelist_policy` / `block_policy` / `direct_policy` 默认是 `DIRECT` / `REJECT` / `DIRECT`，都是内置策略，不用改。

## 常见报错

| 现象 | 原因 | 解决 |
|---|---|---|
| `模块包含了一条使用了未知策略的规则 … Proxy` | 你的配置里没有叫 `Proxy` 的策略组 | 用方式 B，或按方式 C 改 `proxy_policy` |
| `规则集 …/block.list 加载失败` | `raw.githubusercontent.com` 网络不通 | 换网络重试，或先开代理 |
| 装了模块但没生效 | 模块里引用的 raw 链接加载失败 | Surge → 配置 → 看远程资源状态 |

---

## 一、目录结构

```
rule-hub/
├── sources/                     ← 【人工维护区】只改这里
│   ├── config.yaml              唯一配置：仓库地址、分类、上游链接、上游许可证
│   ├── whitelist.txt            全局白名单（防去广告误杀）
│   └── custom/                  按主题分文件
│       ├── adblock.txt          ┐
│       ├── stun.txt             ┘ → 归入 block 分类
│       ├── ai.txt / streaming.txt / game.txt / global.txt  → 归入 proxy 分类
│       └── apple.txt / cn.txt   → 归入 direct 分类
├── templates/
│   └── manual-select.conf       脱敏模板配置（自带全套规则，方式 A 用）
├── scripts/
│   └── build.py                 构建脚本（纯标准库，零依赖）
├── dist/                        ← 【自动产物区】不要手改
│   ├── surge/
│   │   ├── domainset/<分类>.list      纯域名 DOMAIN-SET
│   │   ├── ruleset/<分类>.list        IP / 关键字 RULE-SET
│   │   ├── all-in-one.sgmodule        全量模块
│   │   ├── adblock-only.sgmodule      仅拦截
│   │   └── routing-only.sgmodule      仅分流
│   ├── mihomo/{domain,classical}/<分类>.yaml
│   ├── mihomo/rule-providers.yaml
│   ├── quanx/<分类>.list
│   ├── loon/<分类>.list
│   ├── shadowrocket/<分类>.list
│   ├── pipe/
│   │   ├── RuleHub.pmod                 Pipe 子模块：全量
│   │   ├── RuleHub-Adblock.pmod         Pipe 子模块：仅拦截
│   │   ├── RuleHub-Routing.pmod         Pipe 子模块：仅分流
│   │   └── ruleset/<分类>.list          Pipe 用规则集（IP-CIDR6 已转成 IP-CIDR）
│   ├── reka/
│   │   ├── RuleHub.yaml                 Reka 远程 Rule Pool：全量
│   │   ├── RuleHub-Adblock.yaml         Reka 远程 Rule Pool：仅拦截
│   │   ├── RuleHub-Routing.yaml         Reka 远程 Rule Pool：仅分流
│   │   ├── RuleHub.rkmod                Reka 模块（.rkmod）：全量
│   │   ├── RuleHub-Adblock.rkmod        Reka 模块：仅拦截
│   │   └── RuleHub-Routing.rkmod        Reka 模块：仅分流
│   ├── LINKS.md                       全部直链总表
│   ├── CREDITS.md                     上游清单 + 许可证归属
│   ├── build-report.md                构建统计报告
│   └── .buildhash                     内容指纹 + 构建时间戳
└── .github/workflows/update-rules.yml 自动构建工作流
```

---

## 二、四个分类

| 分类 | 策略 | 组成 | 对应 custom 文件 |
|---|---|---|---|
| `whitelist` | DIRECT | 个人白名单 | `whitelist.txt` |
| `block` | REJECT | STUN 拦截 + 去广告（AWAvenue + anti-AD） | `adblock.txt`、`stun.txt` |
| `proxy` | Proxy | AI + 流媒体 + 游戏 + 海外通用 | `ai.txt`、`streaming.txt`、`game.txt`、`global.txt` |
| `direct` | DIRECT | Apple + 国内直连 | `apple.txt`、`cn.txt` |

**生效顺序**：`whitelist → block → proxy → direct`，最后落到主配置的 `FINAL`。

> **一次性对照（2026-12-10）**：分类从 8 个合并为 4 个时，对当时产物里的域名逐一比对了
> 新旧顺序的判定结果，二者一致。这只是那一次构建的检查，不是长期保证——之后上游仍在变化。
>
> 另外开启了**跨分类去重**：只在「总是同时加载」的分类组内做 —— `whitelist → block`、`proxy → direct`。
> 被同组前面分类完全覆盖的条目会从后面分类里剔掉。
> 例如 `supercell.com` 原本同时出现在 `proxy` 和 `direct` 里，去重后只保留在 `proxy`，
> **不再依赖分类顺序**保证走代理。
>
> 不做跨组去重，是为了让 `routing-only` 模块单独使用时不会因为 `block` 缺席而丢规则。

---

## 三、仓库维护（作者用）

### 改规则

修改 `sources/` 并提交到 `main` 后，GitHub Actions 会自动构建；有产物变化且发布成功后，直链才会更新。
Surge 内的远程规则集还需刷新（按 `update-interval` 或手动刷新）。

支持这些写法（脚本自动识别并归一）。行尾可以带 `#` 注释，注释不会进规则：

```
example.com                       # 精确匹配这个域名
.example.net                      # 匹配它和所有子域（换个域名，避免被上面的精确规则吸收）
DOMAIN-SUFFIX,api.example.org     # Surge / Loon / 小火箭
+.api.example.org                 # Clash / Mihomo
||api.example.org^                # AdGuard / ABP
0.0.0.0 api.example.org           # hosts
HOST-SUFFIX,api.example.org       # Quantumult X
```

行尾带策略名没关系：`DOMAIN-SUFFIX,google.com,Proxy` 里的 `,Proxy` 会自动剥掉。

### 加白名单

`sources/whitelist.txt`：

```
example.com        # 只放行这一个域名
.example.net       # 放行它 + 所有子域（推荐）
```

白名单走两道保险：编译期从 `block` 里剔除；运行时生成独立 `whitelist.list` 排在 `block` 前面。

### 加上游

1. 在 `config.yaml` 对应分类的 `sources:` 加 `url` + `format`
2. 在 `upstreams:` 补一条元信息（作者、许可证、LICENSE 链接）

### 本地验证

```bash
python3 scripts/build.py            # 正常构建（联网拉上游）
python3 scripts/build.py --offline  # 只用 .cache 快照，不联网
python3 scripts/build.py --check    # 默认联网、解析校验，不写盘
```

`--check` 默认联网、不写盘；`--offline --check` 需要本地已有上游缓存，且不校验最终生成产物。
新 clone 的仓库只有 `.cache/meta.json`（计数），没有上游快照。

---

## 四、模块参数说明

全量模块有四个参数，默认值如下：

| 参数 | 默认 | 说明 |
|---|---:|---|
| `whitelist_policy` | `DIRECT` | 白名单放行 |
| `block_policy` | `REJECT` | STUN + 去广告拦截 |
| `proxy_policy` | `Proxy` | 海外代理 |
| `direct_policy` | `DIRECT` | Apple + 国内 |

**只有 `proxy_policy` 需要你自己匹配**，其余三个都是内置策略。
模板配置里的组名就是 `Proxy`，所以方式 A 不用改。

模块的 `[Rule]` 会被 Surge 插到主配置规则表的**最顶端**：

- 不会覆盖你的 `FINAL`（模块里不写 FINAL，构建时有断言）
- 会优先于主配置的普通规则——这正是我们要的
- 保留主配置里需要的自定义规则和 `FINAL`；**已命中模块的流量不会再匹配后面的普通规则**
- 需要拦截和分流就用全量模块，**不要再叠加本仓库的拆分模块**

三个模块**不要同时启用**。

---

## 五、其它客户端

### Mihomo / Clash

把 `dist/mihomo/rule-providers.yaml` 合并进配置，然后：

```yaml
rules:
  # 白名单 → 拦截 → 代理 → 直连（每个分类的 domain 与 classical 两份都要引用）
  - RULE-SET,rh-whitelist,DIRECT
  - RULE-SET,rh-block,REJECT
  - RULE-SET,rh-block-classical,REJECT
  - RULE-SET,rh-proxy,PROXY
  - RULE-SET,rh-proxy-classical,PROXY
  - RULE-SET,rh-direct,DIRECT
  - RULE-SET,rh-direct-classical,DIRECT
  - MATCH,PROXY
```

> 把 `PROXY` 替换成你配置里实际使用的策略组名。

> `rule-providers` 里一共 7 个 provider：4 个 `behavior: domain`（whitelist/block/proxy/direct）
> 加 3 个 `behavior: classical`（block/proxy/direct，放 IP 与关键字规则）。
> `whitelist` 是纯域名表，没有 classical 版本；**三个 classical 少引用一个，对应的 IP/关键字规则就不会生效**。
>
> `DOMAIN-WILDCARD` 规则已在 Mihomo v1.19.35 实测可用；其他 Clash 内核是否支持请自行确认。

### Quantumult X

QX 用 `HOST` / `HOST-SUFFIX` / `IP6-CIDR`（脚本已映射）；QX **不支持 `no-resolve`**，产物已剥离。
引用时每份规则集都要绑定策略，顺序按 **白名单 → 拦截 → 代理 → 直连**：

```ini
[filter_remote]
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/whitelist.list, tag=rulehub-whitelist, force-policy=direct, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/block.list,     tag=rulehub-block,     force-policy=reject, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/proxy.list,     tag=rulehub-proxy,     force-policy=你的代理策略组, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/quanx/direct.list,    tag=rulehub-direct,    force-policy=direct, enabled=true
```

> **配置示例（未做真机验证）**：`force-policy` 填 QX 里实际存在的策略名（`direct` / `reject` / 你的节点或策略组）。
> QX 先匹配 `[filter_local]` 再按顺序匹配 `[filter_remote]`——如果你本地规则里有宽泛规则，
> 把白名单那一行放进 `[filter_local]` 顶部更稳。

### Loon

在 Loon 的远程规则里添加四份 `dist/loon/<分类>.list`，**按 白名单 → 拦截 → 代理 → 直连 排序**，
并分别绑定策略 DIRECT / REJECT / 你的代理策略 / DIRECT。配置文件写法参考：

```
[Remote Filter]
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/whitelist.list, tag=rulehub-whitelist, policy=direct, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/block.list,     tag=rulehub-block,     policy=reject, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/proxy.list,     tag=rulehub-proxy,     policy=你的代理策略组, enabled=true
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/loon/direct.list,    tag=rulehub-direct,    policy=direct, enabled=true
```

> **配置示例（未做真机验证）**：字段名以你所用 Loon 版本为准。

### Shadowrocket

在「配置 → 规则集」里添加四份 `dist/shadowrocket/<分类>.list`，顺序同上并分别选择策略。
配置文件里对应写法：

```
[Rule]
RULE-SET,https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/whitelist.list,DIRECT
RULE-SET,https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/block.list,REJECT
RULE-SET,https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/proxy.list,你的代理策略组
RULE-SET,https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/shadowrocket/direct.list,DIRECT
```

> **配置示例（未做真机验证）**：`RULE-SET` 行放到 `FINAL` 之前。

### Pipe（.pmod 子模块）

Pipe 用 **JSON5 profile + `.pmod`（JavaScript）模块**，和 Surge 的 `.sgmodule` 不是一套语法。
本仓库生成三个 **Pipe 子模块**（对应 Surge 的三个模块，每个都带对应的 policy 设置，规则顺序与 Surge 一致，不含 `final`）：

| 文件 | 用途 |
|---|---|
| `dist/pipe/RuleHub.pmod` | 全量（白名单 → 拦截 → 代理 → 直连） |
| `dist/pipe/RuleHub-Adblock.pmod` | 仅拦截（白名单放行 + STUN + 去广告） |
| `dist/pipe/RuleHub-Routing.pmod` | 仅分流（代理 + 直连） |

- 模块链接：`https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/<上面文件名>`
- sha256 见 `LINKS.md`（从链接 import 子模块时必填，否则 Pipe 拒绝）；三个模块**互斥，只装一个**。

Pipe 的 profile 不能单独运行，需要一个顶层 `.pmod`。把它和你的 `*.json5` 放同一目录：

```js
// @pipe-pmod 1
import profile from "./<你的profile>.json5" with { type: "profile" };
import ruleHub from "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/RuleHub.pmod" with { type: "pmod", sha256: "<见 LINKS.md>" };

export default {
  meta: { name: "My Pipe" },
  configure(ctx) {
    ctx.use(ruleHub);
    ctx.use(profile);
  },
};
```

- 子模块的规则优先于 profile 的规则（与 Surge 模块插到顶部一致）。
- 默认 `proxy_policy=Proxy`，代理组不叫 Proxy 时在模块设置里改。
- `domainset` 用 `format: "domain-set"` 直接读 `dist/surge/domainset/*.list`；
  Pipe 没有 `IP-CIDR6`，所以 ruleset 用 `dist/pipe/ruleset/*.list`（已转成 `IP-CIDR`）。
- 模块里那一条 `IP-ASN` 规则（取 proxy 规则集里本来就有的 ASN）用于触发 Pipe 加载 ASN 数据库。
- 本机没有 Pipe 的 `pipe` CLI，只做了 Node 语法检查；请在设备上 `pipe check` / 应用内检查一次。

### Reka（远程 Rule Pool / .rkmod 模块）

Reka（[getreka.com](https://getreka.com)）用 **YAML profile**，支持四池架构：节点池 / 策略池 / **规则池（Rule Pool）** / DNS 池。本仓库提供两种用法：**远程 Rule Pool**（挂到规则池，带 `proxy` 插槽自动绑定）和 **`.rkmod` 模块**（相当于 Surge 模块，在 Modules 里从 URL 安装）。两者二选一。

#### Rule Pool（远程挂载）

| 文件 | 用途 |
|---|---|
| `dist/reka/RuleHub.yaml` | 全量（白名单 → 拦截 → 代理 → 直连） |
| `dist/reka/RuleHub-Adblock.yaml` | 仅拦截（白名单放行 + STUN + 去广告） |
| `dist/reka/RuleHub-Routing.yaml` | 仅分流（代理 + 直连） |

- 链接：`https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/<上面文件名>`
- 用法：Reka → Profiles → Rule Pool → `+` → **Attach Rule Pool → Remote**，粘贴对应文件的 raw 链接，添加后启用（iPhone 向右滑 / Mac 打开开关）。
- ⚠️ **优先级**：Reka 的规则池默认是 `default`，评估顺序为 highest → 本配置/拖拽 → default → lowest → MATCH。如果 profile 自己已有 `IP-CIDR,100.64.0.0/10,DIRECT` 这类规则，它会先命中；要像 Surge 模块一样置顶，请把 Rule Pool 设为 **highest**（或拖到最前），或改用 `.rkmod` 模块。
- 规则池只含 `schema-version`、`rule-sets`、`rules`，**不含 MATCH**，兜底仍由你的主配置 / Thin Profile 决定（与 Surge 模块不写 FINAL 同理）。
- 目标策略：`whitelist` → 内置 `direct`，`block` → 内置 `reject`，`proxy` → **插槽 `proxy`**，`direct` → 内置 `direct`。挂载时 Reka 会按「同源组 → 本地组 → 已挂载策略池」的顺序自动绑定 `proxy` 插槽；找不到同名组时在池里手工点一下绑定即可。

#### .rkmod 模块（Modules 里从 URL 安装）

| 文件 | 用途 |
|---|---|
| `dist/reka/RuleHub.rkmod` | 全量 |
| `dist/reka/RuleHub-Adblock.rkmod` | 仅拦截 |
| `dist/reka/RuleHub-Routing.rkmod` | 仅分流 |

- 链接：`https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/reka/<上面文件名>`
- 用法：Reka → Modules → 添加模块 → 从 URL 安装（会先显示「预览模块」，再点「安装并启用」）。
- **模块文件必须带 `kind: module`**。如果把 Rule Pool 的 `.yaml` 贴进 Modules，会看到截图里那种 `第 4 行 schema-version / 第 5 行 rule-sets … unknown module field` 的报错——那是 Rule Pool，不是模块；要模块请用 `.rkmod`。
- 模块规则优先于主配置规则（等价于 Surge 模块插到规则表最顶端）。四个策略参数默认：白名单=`direct`、拦截=`reject`、代理=`Proxy`、直连=`direct`，代理组不叫 `Proxy` 时在模块参数里改。
- 模块里 `rule-sets` 直接引用 `dist/surge/domainset/*.list` / `dist/surge/ruleset/*.list`；模块 schema 的 rule-set 没有 `interval` 字段，所以和 Rule Pool 不同，它不在这里写更新间隔。

#### 两者共用

- 规则集直接读本仓库产物：
  - `dist/surge/domainset/<分类>.list` → `behavior: domain`（前导 `.` 表示后缀，Reka 原生支持）
  - `dist/surge/ruleset/<分类>.list` → `behavior: classical`（Surge 条件，一行一条；Reka 原生支持 `IP-CIDR6`，无需转换）
- 三种变体互斥，按用途只装一个；Rule Pool 和 .rkmod 也别同时启用。只含规则、不含节点；节点请用 Reka 自己的节点订阅 / Node Pool。
- Reka 端能力（`getreka.com` 文档）：也支持导入 Clash / Mihomo / Surge / Loon / QX / Shadowrocket / sing-box，但本仓库的 Reka 产物是原生格式，不需要转换。

> Reka 文档在 `getreka.com`（直连若被 Cloudflare 拦截，开代理后即可访问）；核心字段参考其 Profile Reference 的 Rules and Rule Sets 页，模块字段见 `.rkmod` 规范。

---

## 六、设计决策

| 决策 | 原因 |
|---|---|
| 模块用 `#!requirement=` 而不是 `#!system=ios,macos` | 官方 `#!system` 只定义单值，逗号写法无文档支持 |
| 模块里绝不写 `FINAL` | 模块规则在主配置之前，写 FINAL 会截胡主配置兜底 |
| 分类按「策略 + 优先级」合并成 4 张 | 一张规则集只能有一个策略；合并减少查表次数（实测 0.55 → 0.41ms） |
| 保留 23 条 `DOMAIN-KEYWORD` | 匹配随机子域，无法穷举成 SUFFIX |
| IP 类规则自动补 `no-resolve` | 避免匹配阶段触发多余 DNS |
| QX 产物剥掉 `no-resolve` | QX 不支持该修饰符 |
| `.cn` 单标签后缀放 RULE-SET | DOMAIN-SET 里的 `.cn` 语义依赖实现，`DOMAIN-SUFFIX,cn` 无歧义 |
| 上游失败回退缓存、条数暴跌熔断 | 防止上游 404 把几万条规则清空 |
| 内容没变沿用上次时间戳 | 让无变化的定时构建不产生垃圾提交 |
| 跨分类去重 | 只在 `whitelist→block`、`proxy→direct` 两组内做；跨组会破坏「仅分流」模块独立可用 |
| 受保护域名守卫 | `protect:` 里的域名若被上游整域拦截，自动剔除那条宽泛规则并告警 |
| 产物先暂存再替换 | 先生成到 `.dist-staging`，校验通过才替换 `dist/`；中途失败时旧产物不变 |
| 构建末尾校验引用 | Surge 模块与 Mihomo providers 引用的本仓库文件必须存在且至少有一条有效规则，否则构建失败 |
| Reka 用远程 Rule Pool，不生成整份 profile | 四池架构里规则池可独立挂载；池内不写 MATCH，`proxy` 用插槽由 Reka 挂载时绑定，节点/DNS/策略池仍由用户的 Reka 配置提供 |
| Reka 另给 `.rkmod` 模块 | 有人会在 Modules 里从 URL 安装；模块文件必须 `kind: module`（Rule Pool 的 YAML 会被报 unknown module field）。模块规则优先于主配置，策略目标用 policy 参数，默认对齐 Surge 模块 |

---

## 七、排错（作者）

| 现象 | 原因与处理 |
|---|---|
| Actions 红色，日志 `403` | 没开 Settings → Actions → Workflow permissions 读写 |
| `上游拉取失败且无可用缓存` | GitHub 访问不了该 raw，或上游删了文件 |
| `条数暴跌` | 上游返回残缺文件，脚本熔断；等恢复或调低 `shrink_guard_ratio` |
| 模块装了不生效 | 确认 `config.yaml` 的 `repo` 正确、`dist/` 已被 Actions 提交 |
| 参数没生效 | 先检查模块是否启用、策略名是否一致 |
| 远程规则没更新 | 检查 Surge 的外部资源状态并刷新 |
| 模块文件本身有新版 | 检查模块更新；确实需要时再删除重装 |
| 去广告误杀正常站点 | 往 `sources/whitelist.txt` 加 `.该站点域名` |
| 某平台少了规则 | 看 `build-report.md` 的「不兼容规则跳过明细」 |
| `USER-AGENT` / `PROCESS-NAME` 被跳过 | 解析阶段不收录这两类规则；YouTube、Netflix 等仍由域名/IP 规则分流，不等于整个服务没分流 |
| `.gitignore` 不生效 | 文件名前带零宽空格（U+200B），需手动重命名 |

---

## 八、许可

本仓库聚合了多个开源规则集，来源与许可证见 **[CREDITS.md](CREDITS.md)**。
`LICENSE`（GPL-3.0）仅覆盖 `scripts/`、`sources/`、`templates/` 中的原创部分；各上游规则按各自许可证分发。
