# 来源与致谢

> 本文件由 `scripts/build.py` **自动生成，请勿手改**。
> 新增上游时，请同时在 `sources/config.yaml` 的 `upstreams:` 里补一条元信息。

构建时间：`2026-12-10 01:22 (+0800)`

本仓库不生产规则内容，只做**聚合、清洗与格式转换**。
以下上游的版权归各自作者所有，本仓库按各自许可证分发其衍生规则集。

## 一、上游清单

| 上游仓库 | 名称 | 作者 | 许可证 | LICENSE 原文 | 引用分类 | 解析条数 |
|---|---|---|---|---|---|---:|
| [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | AWAvenue-Ads-Rule | TG-Twilight | GPL-3.0 | [原文](https://github.com/TG-Twilight/AWAvenue-Ads-Rule/blob/main/LICENSE) | `adblock` | 980 |
| [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) | ios_rule_script | blackmatrix7 | GPL-2.0 | [原文](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) | `ai`、`streaming`、`game`、`apple`、`global`、`cn` | 8158 |
| [privacy-protection-tools/anti-AD](https://github.com/privacy-protection-tools/anti-AD) | anti-AD | gently | MIT | [原文](https://github.com/privacy-protection-tools/anti-AD/blob/master/LICENSE) | `adblock` | 102453 |

## 二、各分类的许可证归属

| 分类 | 产物前缀 | 血缘 | 适用许可证 |
|---|---|---|---|
| 个人白名单 | `whitelist` | 本仓库自建 | GPL-3.0 |
| STUN 拦截（防 WebRTC 泄露） | `stun` | 本仓库自建 | GPL-3.0 |
| 去广告拦截 | `adblock` | AWAvenue-Ads-Rule（GPL-3.0） + anti-AD（MIT） | GPL-3.0 |
| AI 服务 | `ai` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| 海外流媒体 | `streaming` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| 游戏平台 | `game` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| Apple 服务 | `apple` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| 海外通用 | `global` | ios_rule_script（GPL-2.0） | GPL-2.0 |
| 国内直连 | `cn` | ios_rule_script（GPL-2.0） | GPL-2.0 |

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
- 根目录 `LICENSE`（GPL-3.0）覆盖 `scripts/`、`sources/` 中的原创部分。

## 五、权利声明

本仓库不对任何上游规则内容主张著作权。
若权利人认为本仓库的聚合方式不妥，请提交 Issue，会在 24 小时内移除相关分类或文件。
