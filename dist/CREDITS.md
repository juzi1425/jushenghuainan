# 来源与致谢

> 本文件由 `scripts/build.py` **自动生成，请勿手改**。
> 新增上游时，请同时在 `sources/config.yaml` 的 `upstreams:` 里补一条元信息。

构建时间：`2026-12-26 16:18 (+0800)`

本仓库不生产规则内容，只做**聚合、清洗与格式转换**。
以下上游的版权归各自作者所有，本仓库按各自许可证分发其衍生规则集。

## 一、上游清单

| 上游仓库 | 名称 | 作者 | 许可证 | LICENSE 原文 | 引用分类 | 解析条数 |
|---|---|---|---|---|---|---:|
| [AdAway/adaway.github.io](https://github.com/AdAway/adaway.github.io) | AdAway default blocklist | AdAway | CC BY 3.0 | [原文](https://github.com/AdAway/adaway.github.io/blob/master/LICENSE.md) | `block` | 6538 |
| [Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) | AdRules DNS List | Cats-Team | 0BSD | [原文](https://github.com/Cats-Team/AdRules/blob/master/LICENSE) | `block` | 230243 |
| [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | AWAvenue-Ads-Rule | TG-Twilight | GPL-3.0 | [原文](https://github.com/TG-Twilight/AWAvenue-Ads-Rule/blob/main/LICENSE) | `block` | 996 |
| [VirgilClyne/GetSomeFries](https://github.com/VirgilClyne/GetSomeFries) | GetSomeFries | VirgilClyne | GPL-3.0 | [原文](https://github.com/VirgilClyne/GetSomeFries/blob/main/LICENSE) | `block` | 64 |
| [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) | ios_rule_script | blackmatrix7 | GPL-2.0 | [原文](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) | `proxy`、`direct` | 10184 |
| [easylist/easylistchina](https://github.com/easylist/easylistchina) | EasyList China | easylist | GPL-3.0 / CC BY-SA 3.0 | [原文](https://github.com/easylist/easylistchina) | `block` | 5531 |
| [hagezi/dns-blocklists](https://github.com/hagezi/dns-blocklists) | HaGeZi DNS Blocklists | hagezi | GPL-3.0 | [原文](https://github.com/hagezi/dns-blocklists/blob/main/LICENSE) | `block` | 18844 |
| [hoshsadiq/adblock-nocoin-list](https://github.com/hoshsadiq/adblock-nocoin-list) | NoCoin Filter | hoshsadiq | MIT | [原文](https://github.com/hoshsadiq/adblock-nocoin-list/blob/master/LICENSE) | `block` | 312 |
| [privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD) | anti-AD | gently | MIT | [原文](https://github.com/privacy-protection-tools/anti-AD/blob/master/LICENSE) | `block` | 105430 |

## 二、各分类的许可证归属

| 分类 | 产物前缀 | 血缘 | 适用许可证 |
|---|---|---|---|
| 个人白名单 | `whitelist` | 本仓库自建 | GPL-3.0 |
| 拦截（STUN + 去广告） | `block` | AWAvenue-Ads-Rule（GPL-3.0） + anti-AD（MIT） + adaway.github.io（CC BY 3.0） + AdRules（0BSD） + easylistchina（GPL-3.0 / CC BY-SA 3.0） + dns-blocklists（GPL-3.0） + adblock-nocoin-list（MIT） + GetSomeFries（GPL-3.0） | GPL-3.0 |
| 海外代理 | `proxy` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| 直连（Apple + 国内） | `direct` | ios_rule_script（GPL-2.0） | GPL-2.0 |

## 三、修改声明

上游规则集在本仓库构建时均被**修改**（GPL-2.0 §2(a) / GPL-3.0 §5(a) 要求标注）：

1. 精确去重
2. 父域吸收压缩（`.example.com` 吸收 `a.example.com`）
3. 白名单剔除
4. 格式转换（Surge DOMAIN-SET / RULE-SET、Mihomo YAML、Quantumult X filter、Loon、Shadowrocket）

每份产物文件的头部都带来源与修改日期；逐次统计见 `dist/build-report.md`。

## 四、许可证分区说明

本仓库为**聚合分发（aggregate）**，不同产物文件适用不同许可证：

- GPL-3.0 与 GPL-2.0 **互不兼容**，因此不会把这两类上游的规则合并进同一份产物文件；
- MIT 与 GPL 兼容，可并入 GPL 产物；
- 根目录 `LICENSE`（GPL-3.0）覆盖 `scripts/`、`sources/`、`templates/` 中的原创部分。

## 五、权利声明

本仓库不对任何上游规则内容主张著作权。
若权利人认为本仓库的聚合方式不妥，请提交 Issue，会在 24 小时内移除相关分类或文件。

## 六、随附许可证原文

### MIT（anti-AD）

```
MIT License

Copyright (c) 2017-2019 gently

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### GPL-3.0（AWAvenue-Ads-Rule）

全文见本仓库根目录 `LICENSE`。

### GPL-2.0（ios_rule_script）

全文见上游仓库：<https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE>。
