> 本仓库聚合了多个开源规则集，来源与许可证见 [CREDITS.md](CREDITS.md)。
# rule-hub · 个人分流与去广告规则总仓库

一个**只放规则**的规则仓库：不存节点、不存 MITM 证书、不存脚本和重写。
每天自动拉取上游 → 清洗去重 → 应用白名单 → 编译成 Surge / Mihomo / Quantumult X / Loon / Shadowrocket 五套产物。

---

## 一、目录结构

```
rule-hub/
├── sources/                     ← 【人工维护区】你只需要动这里
│   ├── config.yaml              唯一配置：仓库地址、分类、上游链接、默认策略
│   ├── whitelist.txt            全局白名单（防去广告误杀）
│   └── custom/
│       ├── adblock.txt          去广告的个人补充规则
│       ├── ai.txt               AI 服务的个人补充规则
│       ├── streaming.txt        流媒体的个人补充规则
│       ├── game.txt             游戏的个人补充规则
│       ├── apple.txt            Apple 的个人补充规则
│       ├── global.txt           海外通用的个人补充规则
│       └── cn.txt               国内直连的个人补充规则
├── scripts/
│   └── build.py                 构建脚本（纯标准库，零依赖）
├── dist/                        ← 【自动产物区】不要手改，每次构建会被覆盖
│   ├── surge/
│   │   ├── domainset/<分类>.list      纯域名 DOMAIN-SET
│   │   ├── ruleset/<分类>.list        IP/关键字 RULE-SET
│   │   ├── all-in-one.sgmodule        全量模块（推荐订阅这个）
│   │   ├── adblock-only.sgmodule      仅去广告
│   │   └── routing-only.sgmodule      仅分流
│   ├── mihomo/{domain,classical}/<分类>.yaml
│   ├── mihomo/rule-providers.yaml     Mihomo 的 providers 片段
│   ├── quanx/<分类>.list
│   ├── loon/<分类>.list
│   ├── shadowrocket/<分类>.list
│   ├── LINKS.md                       全部直链总表
│   └── build-report.md                每次构建的统计报告
└── .github/workflows/update-rules.yml 自动构建工作流
```

**三个区严格分离**：`sources/` 是你的，`scripts/` 是代码，`dist/` 是机器产物。
改规则永远只改 `sources/`，`dist/` 里手改的东西下次构建就没了。

---

## 二、第一次上线（5 分钟）

### 1. 建仓库

GitHub → 右上角 `+` → **New repository** → 填名字（例如 `rule-hub`）→
**Public**（必须公开，否则 raw 直链需要 token，客户端基本订阅不了）→ Create。

### 2. 上传文件

网页版直接把整个 `rule-hub` 目录拖进仓库页面（或用 GitHub Desktop 拖拽）。
确认这些文件都在：

```
sources/config.yaml
sources/whitelist.txt
sources/custom/*.txt
scripts/build.py
.github/workflows/update-rules.yml
```

### 3. 改仓库地址（**唯一必改项**）

打开 `sources/config.yaml`，把第一行改掉：

```yaml
repo: "你的用户名/仓库名"      # 例如 "zhangsan/rule-hub"
```

保存后，Actions 会自动跑一次，产物里的所有链接就都指向你的仓库了。

### 4. 开启 Actions 写权限

仓库 → **Settings** → 左侧 **Actions** → **General** →
拉到最下面 **Workflow permissions** → 选 **Read and write permissions** → **Save**。

> 不开启这一步，构建会成功但 `git push` 会 403 失败。
> 工作流里已经声明了 `permissions: contents: write`，但仓库级设置必须是读写。

### 5. 手动触发一次

仓库 → **Actions** 标签 → 左侧 `Update Rules` → 右侧 **Run workflow** → 绿色按钮。
约 1 分钟后出现绿色对勾，`dist/` 里就有全部产物了。

---

## 三、日常维护（手机上也只要 30 秒）

### 加一条分流规则

GitHub 网页打开 `sources/custom/ai.txt`（或对应分类）→ 铅笔图标编辑 →
加一行 → Commit。**保存即自动触发构建**，1 分钟后直链生效，客户端下次更新就拿到。

支持直接写这些写法（脚本会自动识别并归一）：

```
DOMAIN-SUFFIX,example.com          Surge / Loon / 小火箭
example.com                        纯域名（精确）
.example.com                       泛域名（含子域）
+.example.com                      Clash / Mihomo
||example.com^                    AdGuard / ABP
0.0.0.0 example.com               hosts
HOST-SUFFIX,example.com           Quantumult X
```

**行尾带策略名也没关系**：`DOMAIN-SUFFIX,google.com,Proxy` 里的 `,Proxy` 会被自动剥掉，
不会污染规则集（这是最常见的粘贴事故）。

### 加一条去广告白名单

打开 `sources/whitelist.txt`：

```
example.com        只放行这一个域名
.example.com       放行它 + 所有子域（推荐，等价于原来的 DOMAIN-SUFFIX）
```

保存 → 自动构建。白名单会走两道保险：

1. **编译期**：如果上游广告库里正好有 `.example.com` 或它的子域，直接从去广告规则里删掉；
2. **运行时**：生成独立的 `whitelist.list`，在模块里排在去广告规则**之前**强制放行。
   —— 这条专治「上游拦了泛父域 `.example.com`，而你只想放行 `api.example.com`」的情况：
   去广告规则不动，白名单在它前面把 `api.example.com` 抢走。

### 骨架顺序（不用你操心）

模块里的引用顺序由脚本按分类顺序硬编码，永远是：
**① 白名单 → ② 去广告 → ③ 精准分流（AI/流媒体/游戏/Apple）→ ④ 宽泛分流（海外通用/国内直连）**
—— 前面宽泛规则遮蔽后面精准规则的经典事故，在这里由顺序固定住了。

---

## 四、本地验证（可选）

需要 Python 3.9+，不需要装任何第三方库。

```bash
# 正常构建（联网拉上游，写入 dist/）
python3 scripts/build.py

# 只用 .cache 里的上游快照，不联网（离线调试）
python3 scripts/build.py --offline

# 只解析不写盘（改完解析逻辑后自检）
python3 scripts/build.py --check
```

看结果：

- `dist/build-report.md` —— 每个分类进了多少、去重多少、父域吸收多少、白名单剔除多少
- `dist/LINKS.md` —— 所有直链，直接复制到客户端

---

## 五、在 Surge 里使用

### 1. 导入模块

Surge → 首页 **模块** → 右上角 `+` → **从 URL 安装** → 粘贴：

```
https://raw.githubusercontent.com/你的用户名/rule-hub/main/dist/surge/all-in-one.sgmodule
```

装好后在模块列表里点进去，可以**改策略组名**：每个 `#!arguments` 参数对应一个分类，
默认值分别是 `DIRECT` / `REJECT` / `Proxy`。把 `Proxy` 改成你主配置里真实的策略组名
（比如 `🚀 节点选择`）即可。改完模块里的引用会立刻跟着变，不用重新下载。

### 2. 只想要其中一部分

- 只要去广告 → 订阅 `adblock-only.sgmodule`
- 只要分流 → 订阅 `routing-only.sgmodule`

三个模块**不要同时启用**，否则同一批规则会被引用两次。

### 3. 验证是否命中

Surge → **最近请求** → 点任意一条 → 看「规则」一栏，会显示命中的是
`RULE-SET: rh-adblock` 这类来源；白名单命中会显示 `domainset/whitelist.list`。
如果白名单没生效，先确认模块里 `whitelist_policy` 是 `DIRECT`。

### 4. 一个重要前提

模块的 `[Rule]` 会被 Surge 插到主配置规则表的**最顶端**，所以：

- 它**不会**覆盖你的 `FINAL` 兜底（模块里刻意不写 `FINAL`，构建时也有硬断言拦截）；
- 但它**会**优先于主配置里所有规则。如果你主配置里有一条 `DOMAIN-SUFFIX,cn,DIRECT`，
  模块的去广告规则依然在它前面生效 —— 这正是我们要的。

---

## 六、其它客户端

### Mihomo / Clash

把 `dist/mihomo/rule-providers.yaml` 的内容合并进你的配置，然后在 `rules:` 里引用：

```yaml
rules:
  - RULE-SET,rh-whitelist,DIRECT
  - RULE-SET,rh-adblock,REJECT
  - RULE-SET,rh-ai,PROXY
  - RULE-SET,rh-streaming,PROXY
  - RULE-SET,rh-game,PROXY
  - RULE-SET,rh-apple,DIRECT
  - RULE-SET,rh-global,PROXY
  - RULE-SET,rh-cn,DIRECT
  - MATCH,PROXY
```

### Quantumult X

设置 → 分流 → 引用，添加 `dist/quanx/<分类>.list` 的 raw 链接即可。
QX 用 `HOST` / `HOST-SUFFIX` / `IP6-CIDR`，脚本已自动映射；QX **不支持 `no-resolve`**，
产物里已剥离该参数。

### Loon

配置 → 规则 → 远程规则，引用 `dist/loon/<分类>.list`。

### Shadowrocket

配置 → 添加规则集，引用 `dist/shadowrocket/<分类>.list`（Surge 兼容格式）。

---

## 七、设计决策（为什么这么写）

| 决策 | 原因 |
|---|---|
| 模块用 `#!requirement=` 而不是 `#!system=ios,macos` | 官方 `#!system` 只定义单值（`#!system=mac`），逗号写法没有文档支持，可能整块失效 |
| 模块里绝不写 `FINAL` | 模块规则在主配置之前，写 `FINAL` 会截胡主配置的兜底，属于事故级错误。脚本里有断言，出现即构建失败 |
| IP 类规则自动补 `no-resolve` | 避免规则匹配阶段触发多余的 DNS 解析 |
| QX 产物剥掉 `no-resolve` | QX 不支持该修饰符，带上会整行报错 |
| `.cn` 这类单标签后缀不放进 DOMAIN-SET | DOMAIN-SET 里的 `.cn` 语义依赖实现，改放 RULE-SET 写成 `DOMAIN-SUFFIX,cn` 无歧义 |
| 上游失败回退缓存、条数暴跌熔断 | 防止上游 404 / 返回半截文件时把几万条规则清空 |
| 内容没变就沿用上次时间戳 | 让每天的定时构建在无变化时 `git diff` 为空，不产生垃圾提交 |
| `push` 触发只监听 `sources/**` `scripts/**` | 监听 `dist/**` 会让自动提交形成无限循环 |

---

## 八、排错

| 现象 | 原因与处理 |
|---|---|
| Actions 红色，日志 `403` | 没开 Settings → Actions → Workflow permissions 的读写权限 |
| Actions 红色，日志 `上游拉取失败且无可用缓存` | GitHub 访问不了该 raw 域名，或上游删了文件。看 `build-report.md` 的「二、上游拉取状态」 |
| Actions 红色，日志 `条数暴跌` | 上游返回了残缺文件，脚本主动熔断保护。等上游恢复，或临时把 `config.yaml` 的 `shrink_guard_ratio` 调低 |
| 模块装上了但不生效 | 模块引用的 raw 链接 404 —— 先确认 `config.yaml` 的 `repo` 改过、且 `dist/` 已经被 Actions 提交过 |
| 去广告误杀了正常站点 | 往 `sources/whitelist.txt` 加 `.该站点域名`，等 1 分钟构建完，客户端更新规则集 |
| 某平台少了规则 | 看 `build-report.md` 的「三、不兼容规则跳过明细」，里面按分类和规则类型列了被跳过的东西 |
