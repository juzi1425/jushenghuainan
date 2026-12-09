# rule-hub · 个人分流与去广告规则总仓库

一个**只放规则**的规则仓库：不存节点、不存 MITM 证书、不存脚本和重写。
每天自动拉取上游 → 清洗去重 → 应用白名单 → 编译成 Surge / Mihomo / Quantumult X / Loon / Shadowrocket 五套产物。

---

## 一、目录结构

```
rule-hub/
├── sources/                     ← 【人工维护区】你只需要动这里
│   ├── config.yaml              唯一配置：仓库地址、分类、上游链接、上游许可证
│   ├── whitelist.txt            全局白名单（防去广告误杀）
│   └── custom/                  按主题分文件，改哪类去哪个文件
│       ├── adblock.txt          ┐
│       ├── stun.txt             ┘ → 归入 block 分类
│       ├── ai.txt               ┐
│       ├── streaming.txt        │
│       ├── game.txt             │ → 归入 proxy 分类
│       ├── global.txt           ┘
│       ├── apple.txt            ┐
│       └── cn.txt               ┘ → 归入 direct 分类
├── scripts/
│   └── build.py                 构建脚本（纯标准库，零依赖）
├── dist/                        ← 【自动产物区】不要手改，每次构建会被覆盖
│   ├── surge/
│   │   ├── domainset/<分类>.list      纯域名 DOMAIN-SET
│   │   ├── ruleset/<分类>.list        IP / 关键字 RULE-SET
│   │   ├── all-in-one.sgmodule        全量模块（推荐订阅这个）
│   │   ├── adblock-only.sgmodule      仅拦截（白名单 + STUN + 去广告）
│   │   └── routing-only.sgmodule      仅分流（海外代理 + 直连）
│   ├── mihomo/{domain,classical}/<分类>.yaml
│   ├── mihomo/rule-providers.yaml     Mihomo 的 providers 片段
│   ├── quanx/<分类>.list
│   ├── loon/<分类>.list
│   ├── shadowrocket/<分类>.list
│   ├── LINKS.md                       全部直链总表
│   ├── CREDITS.md                     上游清单 + 许可证归属（自动生成）
│   ├── build-report.md                每次构建的统计报告
│   └── .buildhash                     内容指纹 + 构建时间戳
└── .github/workflows/update-rules.yml 自动构建工作流
```

**三个区严格分离**：`sources/` 是你的，`scripts/` 是代码，`dist/` 是机器产物。
改规则永远只改 `sources/`，`dist/` 里手改的东西下次构建就没了。

---

## 二、四个分类

按「策略相同 + 不互相抢先」合并成 4 张表，减少客户端查表次数。

| 分类 | 策略 | 组成 | 对应哪些 custom 文件 |
|---|---|---|---|
| `whitelist` | DIRECT | 个人白名单 | `whitelist.txt` |
| `block` | REJECT | STUN 拦截 + 去广告（AWAvenue + anti-AD） | `adblock.txt`、`stun.txt` |
| `proxy` | Proxy | AI + 流媒体 + 游戏 + 海外通用 | `ai.txt`、`streaming.txt`、`game.txt`、`global.txt` |
| `direct` | DIRECT | Apple + 国内直连 | `apple.txt`、`cn.txt` |

**生效顺序**：`whitelist → block → proxy → direct`，最后落到主配置的 `FINAL`。

> 合并前逐域名验证过：**0 个域名的最终策略发生变化**。
>
> 另外开启了**跨分类去重**：被前面分类完全覆盖的条目会从后面的分类里剔掉（本次剔除 181 条）。
> 例如 `supercell.com` 原本同时出现在 `proxy` 和 `direct` 里（上游 China_Domain 收录了它），
> 去重后只保留在 `proxy`，**不再依赖分类顺序**保证走代理。

---

## 三、第一次上线（5 分钟）

### 1. 建仓库

GitHub → 右上角 `+` → **New repository** → 填名字 → **Public**（必须公开，否则 raw 直链要 token）→ Create。
下面三个勾**全部不要勾**（README / .gitignore / license），会和上传的文件打架。

### 2. 上传文件

网页版把 `sources/`、`scripts/`、`.github/`、`README.md`、`CREDITS.md`、`LICENSE` 拖进仓库。
⚠️ 浏览器的拖拽上传会**过滤掉 `.` 开头的文件**，`.github/workflows/update-rules.yml` 和 `.gitignore` 要手动建：
**Add file → Create new file** → 文件名直接输入 `.github/workflows/update-rules.yml`（打斜杠会自动建目录）→ 粘贴内容。

### 3. 改仓库地址（**唯一必改项**）

`sources/config.yaml` 第 8 行：

```yaml
repo: "你的用户名/仓库名"
```

保存后 Actions 自动跑一次，产物里的所有链接就都指向你的仓库了。

### 4. 开启 Actions 写权限

仓库 → **Settings** → **Actions** → **General** → 拉到底 → **Workflow permissions** → 选 **Read and write** → Save。

> 不开这一步，构建会成功但 `git push` 会 403。

### 5. 手动触发一次

**Actions** → 左侧 `Update Rules` → 右侧 **Run workflow**。约 1~2 分钟出绿勾，`dist/` 里就有全部产物。

---

## 四、日常维护（手机上也只要 30 秒）

### 加一条分流规则

改对应的 custom 文件，例如加一个 AI 域名 → 编辑 `sources/custom/ai.txt` → 加一行 → Commit。
**保存即自动触发构建**，1 分钟后直链生效。

支持这些写法（脚本会自动识别并归一）：

```
DOMAIN-SUFFIX,example.com          Surge / Loon / 小火箭
example.com                        纯域名（精确）
.example.com                       泛域名（含子域）
+.example.com                      Clash / Mihomo
||example.com^                    AdGuard / ABP
0.0.0.0 example.com               hosts
HOST-SUFFIX,example.com           Quantumult X
```

**行尾带策略名也没关系**：`DOMAIN-SUFFIX,google.com,Proxy` 里的 `,Proxy` 会被自动剥掉。

### 加一条去广告白名单

打开 `sources/whitelist.txt`：

```
example.com        只放行这一个域名
.example.com       放行它 + 所有子域（推荐，等价于 DOMAIN-SUFFIX）
```

白名单走两道保险：

1. **编译期**：如果上游广告库里正好有该域或它的子域，直接从 `block` 表里删掉；
2. **运行时**：生成独立的 `whitelist.list`，在模块里排在 `block` **之前**强制放行。
   专治「上游拦了泛父域 `.example.com`，而你只想放行 `api.example.com`」——拦截规则不动，白名单先抢走。

### 加一个上游

1. 在 `config.yaml` 对应分类的 `sources:` 下加 `url` + `format`
2. 在 `upstreams:` 里补一条元信息（作者、许可证、LICENSE 链接），否则 CREDITS 里会标「未声明」

---

## 五、本地验证（可选）

需要 Python 3.9+，不需要装任何第三方库。

```bash
python3 scripts/build.py            # 正常构建（联网拉上游）
python3 scripts/build.py --offline  # 只用 .cache 快照，不联网
python3 scripts/build.py --check    # 只解析不写盘
```

看结果：`dist/build-report.md`（统计）、`dist/LINKS.md`（所有直链）。

---

## 六、在 Surge 里使用

### 1. 导入模块

Surge → **模块** → `+` → **从 URL 安装**：

```
https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/all-in-one.sgmodule
```

### 2. 四个参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `whitelist_policy` | `DIRECT` | 白名单放行 |
| `block_policy` | `REJECT` | STUN + 去广告拦截 |
| `proxy_policy` | `Proxy` | 海外代理 |
| `direct_policy` | `DIRECT` | Apple + 国内 |

改成你主配置里真实的策略组名即可，模块引用会立刻跟着变，不用重新下载。

### 3. 三个模块不要同时启用

- 全量 → `all-in-one.sgmodule`
- 只要拦截 → `adblock-only.sgmodule`
- 只要分流 → `routing-only.sgmodule`

### 4. 验证命中

Surge → **最近请求** → 点任意一条 → 看「规则」栏，会显示命中的来源（`block.list` / `proxy.list` / `direct.list`）。
白名单命中会显示 `whitelist.list` 且走 DIRECT。

### 5. 一个重要前提

模块的 `[Rule]` 会被 Surge 插到主配置规则表的**最顶端**：

- **不会**覆盖你的 `FINAL`（模块里刻意不写 `FINAL`，构建时也有硬断言拦截）
- 但**会**优先于主配置里所有规则——这正是我们要的
- 因此**主配置里不要再写分流规则**，全部交给模块，本地只留 `LAN`、`GEOIP,CN`、`FINAL`

---

## 七、其它客户端

### Mihomo / Clash

把 `dist/mihomo/rule-providers.yaml` 合并进配置，然后在 `rules:` 里引用：

```yaml
rules:
  - RULE-SET,rh-whitelist,DIRECT
  - RULE-SET,rh-block,REJECT
  - RULE-SET,rh-proxy,PROXY
  - RULE-SET,rh-direct,DIRECT
  - MATCH,PROXY
```

### Quantumult X

设置 → 分流 → 引用，添加 `dist/quanx/<分类>.list` 的 raw 链接。
QX 用 `HOST` / `HOST-SUFFIX` / `IP6-CIDR`，脚本已自动映射；QX **不支持 `no-resolve`**，产物里已剥离。

### Loon / Shadowrocket

引用 `dist/loon/<分类>.list` 或 `dist/shadowrocket/<分类>.list`（Surge 兼容格式）。

---

## 八、设计决策（为什么这么写）

| 决策 | 原因 |
|---|---|
| 模块用 `#!requirement=` 而不是 `#!system=ios,macos` | 官方 `#!system` 只定义单值（`#!system=mac`），逗号写法没有文档支持，可能整块失效 |
| 模块里绝不写 `FINAL` | 模块规则在主配置之前，写 `FINAL` 会截胡主配置的兜底。脚本有断言，出现即构建失败 |
| 分类按「策略 + 优先级」合并成 4 张 | 一张规则集只能有一个策略；策略相同且不互相抢先的合并，减少客户端查表次数 |
| 保留 23 条 `DOMAIN-KEYWORD` | 它们匹配的是随机子域（`-ad-sign`、`netflixdnstest` 等），无法穷举成 SUFFIX，删了会漏 |
| IP 类规则自动补 `no-resolve` | 避免规则匹配阶段触发多余 DNS 解析 |
| QX 产物剥掉 `no-resolve` | QX 不支持该修饰符，带上会整行报错 |
| `.cn` 这类单标签后缀不放进 DOMAIN-SET | DOMAIN-SET 里的 `.cn` 语义依赖实现，改放 RULE-SET 写成 `DOMAIN-SUFFIX,cn` 无歧义 |
| 上游失败回退缓存、条数暴跌熔断 | 防止上游 404 / 返回半截文件时把几万条规则清空 |
| 内容没变就沿用上次时间戳 | 让每天的定时构建在无变化时 `git diff` 为空，不产生垃圾提交 |
| `push` 触发只监听 `sources/**` `scripts/**` | 监听 `dist/**` 会让自动提交形成无限循环 |
| 跨分类去重 | 被前面分类完全覆盖的条目运行时永远匹配不到，剔掉只让表更小、语义更干净 |
| 受保护域名守卫 | `protect:` 里的域名若被上游整域拦截，自动剔除那条宽泛规则并告警，避免「上游一收录、小米生态全挂」 |

---

## 九、排错

| 现象 | 原因与处理 |
|---|---|
| Actions 红色，日志 `403` | 没开 Settings → Actions → Workflow permissions 的读写权限 |
| Actions 红色，`上游拉取失败且无可用缓存` | GitHub 访问不了该 raw 域名，或上游删了文件。看 `build-report.md` 的「上游拉取状态」 |
| Actions 红色，`条数暴跌` | 上游返回残缺文件，脚本主动熔断。等上游恢复，或临时调低 `shrink_guard_ratio` |
| 模块装上了但不生效 | 模块引用的 raw 链接 404 —— 确认 `config.yaml` 的 `repo` 改过、且 `dist/` 已被 Actions 提交 |
| 改了模块参数没反应 | Surge 不会自动更新已安装模块，改完仓库要**删掉重装** |
| 去广告误杀正常站点 | 往 `sources/whitelist.txt` 加 `.该站点域名`，等 1 分钟构建完 |
| 某平台少了规则 | 看 `build-report.md` 的「不兼容规则跳过明细」，按分类和类型列了被跳过的东西 |

---

## 十、许可

本仓库聚合了多个开源规则集，来源与许可证见 **[CREDITS.md](CREDITS.md)**。
`LICENSE`（GPL-3.0）仅覆盖 `scripts/` 与 `sources/` 中的原创部分；各上游规则按各自许可证分发。
