# 构建报告

- 构建时间：`2026-12-10 01:22 (+0800)`
- 仓库：`juzi1425/jushenghuainan` / 分支 `main`
- 上游更新间隔：86400 秒

**最终规则总数：110,685 条**

## 一、分类总览

| 分类 | 默认策略 | 上游条数 | 去重 | 父域吸收 | 白名单剔除 | 域名条目 | 其它条目 | 最终 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 个人白名单 `whitelist` | DIRECT | 6 | 0 | 0 | 0 | 6 | 0 | **6** |
| STUN 拦截（防 WebRTC 泄露） `stun` | REJECT | 2 | 0 | 0 | 0 | 2 | 0 | **2** |
| 去广告拦截 `adblock` | REJECT | 103554 | 738 | 281 | 16 | 102516 | 3 | **102519** |
| AI 服务 `ai` | Proxy | 40 | 0 | 0 | 0 | 36 | 4 | **40** |
| 海外流媒体 `streaming` | Proxy | 1368 | 0 | 1 | 0 | 236 | 1131 | **1367** |
| 游戏平台 `game` | Proxy | 94 | 0 | 0 | 0 | 57 | 37 | **94** |
| Apple 服务 `apple` | DIRECT | 1559 | 0 | 0 | 0 | 1559 | 0 | **1559** |
| 海外通用 `global` | Proxy | 1411 | 3 | 2 | 0 | 1345 | 61 | **1406** |
| 国内直连 `cn` | DIRECT | 3692 | 0 | 0 | 0 | 3691 | 1 | **3692** |

## 二、上游拉取状态

| 分类 | 来源 | 状态 | 解析条数 | 跳过 |
|---|---|---|---:|---:|
| stun | `本地 sources/custom/stun.txt` | 本地 | 2 | 0 |
| adblock | `https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/mai...` | 联网 | 980 | 0 |
| adblock | `https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/...` | 联网 | 102453 | 0 |
| adblock | `本地 sources/custom/adblock.txt` | 本地 | 121 | 0 |
| ai | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 35 | 0 |
| ai | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 3 | 0 |
| ai | `本地 sources/custom/ai.txt` | 本地 | 2 | 0 |
| streaming | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 183 | 7 |
| streaming | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 1156 | 2 |
| streaming | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 29 | 2 |
| streaming | `本地 sources/custom/streaming.txt` | 本地 | 0 | 0 |
| game | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 69 | 0 |
| game | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 24 | 0 |
| game | `本地 sources/custom/game.txt` | 本地 | 1 | 0 |
| apple | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 1559 | 0 |
| apple | `本地 sources/custom/apple.txt` | 本地 | 0 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 695 | 8 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 9 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 40 | 6 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 33 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 570 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 4 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 29 | 0 |
| global | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 31 | 0 |
| global | `本地 sources/custom/global.txt` | 本地 | 0 | 0 |
| cn | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 3689 | 0 |
| cn | `本地 sources/custom/cn.txt` | 本地 | 3 | 0 |

## 三、不兼容规则跳过明细

**Mihomo / Clash**

- `adblock` · DOMAIN-WILDCARD 无法无损转换 × 1

**Quantumult X**

- `global` · IP-ASN 无法无损转换 × 6
- `adblock` · DOMAIN-WILDCARD 无法无损转换 × 1
- `ai` · IP-ASN 无法无损转换 × 1

**Loon**

- `global` · IP-ASN 无法无损转换 × 6
- `adblock` · DOMAIN-WILDCARD 无法无损转换 × 1
- `ai` · IP-ASN 无法无损转换 × 1

**Shadowrocket**

- `global` · IP-ASN 无法无损转换 × 6
- `adblock` · DOMAIN-WILDCARD 无法无损转换 × 1
- `ai` · IP-ASN 无法无损转换 × 1

## 四、解析告警

无

## 五、被跳过行样例

- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*YouTubeMusic*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*com.google.ios.youtubemusic*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*youtube*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,YouTube*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,YouTubeMusic*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,com.google.ios.youtube*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,com.google.ios.youtubemusic*`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Argo*`
- `[streaming] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.netflix.mediaclient`
- `[streaming] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Spotify*`
- `[global] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,%E4%BA%91%E7%AB%AF%E7%A1%AC%E7%9B%98*`
- `[global] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*com.google.Drive*`
- `[global] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Google.Drive*`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.android.vending`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.google.android.gms`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.google.android.gsf`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.google.android.play.games`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,BackupandSync`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,nekox.messenger`
- `[global] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,org.telegram.messenger`
