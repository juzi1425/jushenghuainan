# 来源与致谢

本仓库不生产规则内容，只做**聚合、清洗与格式转换**。
以下上游的版权归各自作者所有，本仓库按各自许可证分发其衍生规则集。

## 上游清单

| 上游仓库 | 作者 | 许可证 | 用途 | LICENSE |
|---|---|---|---|---|
| [AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | TG-Twilight | GPL-3.0 | 国产 App 广告/开屏拦截 | [原文](https://github.com/TG-Twilight/AWAvenue-Ads-Rule/blob/main/LICENSE) |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | gently | MIT | 中文广告/跟踪/隐私域名 | [原文](https://github.com/privacy-protection-tools/anti-AD/blob/master/LICENSE) |
| [ios_rule_script](https://github.com/blackmatrix7/ios_rule_script) | blackmatrix7 | 待确认 | 各平台分流规则 | 待补充 |

## 修改声明

上游规则集在本仓库构建时均被**修改**，具体包括：

- 精确去重
- 父域吸收压缩（例如 `.example.com` 吸收 `a.example.com`）
- 白名单剔除
- 格式转换（Surge DOMAIN-SET / RULE-SET、Mihomo YAML、Quantumult X filter、Loon、Shadowrocket）

每次构建的修改量与条数统计见 [`dist/build-report.md`](dist/build-report.md)，
构建时间戳见 `dist/.buildhash`。

## 免责

本仓库仅用于个人网络分流与广告拦截，不提供任何形式的担保。
规则可能误杀正常站点，使用前请自行评估。

## 权利声明

本仓库不对任何上游规则内容主张著作权。`LICENSE` 仅适用于 `scripts/` 与 `sources/` 中的原创部分。

若任何权利人认为本仓库的聚合方式不妥，请提交 Issue，我会在 24 小时内移除相关分类或文件。
