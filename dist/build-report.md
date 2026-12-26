# 构建报告

- 构建时间：`2026-12-26 16:18 (+0800)`
- 仓库：`juzi1425/jushenghuainan` / 分支 `main`
- 上游更新间隔：86400 秒

**最终规则总数：271,264 条**

## 一、分类总览

| 分类 | 默认策略 | 上游条数 | 去重 | 父域吸收 | 白名单剔除 | 跨分类 | 域名条目 | 其它条目 | 最终 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 个人白名单 `whitelist` | DIRECT | 6 | 0 | 0 | 0 | 0 | 6 | 0 | **6** |
| 拦截（STUN + 去广告） `block` | REJECT | 368080 | 96597 | 9309 | 28 | 0 | 262110 | 36 | **262146** |
| 海外代理 `proxy` | Proxy | 2913 | 6 | 18 | 0 | 0 | 1659 | 1230 | **2889** |
| 直连（Apple + 国内） `direct` | DIRECT | 7278 | 560 | 492 | 0 | 3 | 5880 | 343 | **6223** |

## 二、上游拉取状态

| 分类 | 来源 | 状态 | 解析条数 | 唯一 | 跳过 |
|---|---|---|---:|---:|---:|
| block | `https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/mai...` | 联网 | 996 | 991 | 0 |
| block | `https://raw.githubusercontent.com/privacy-protection-tools/anti-AD/...` | 联网 | 105430 | 105430 | 0 |
| block | `https://raw.githubusercontent.com/AdAway/adaway.github.io/master/ho...` | 联网 | 6538 | 6538 | 2 |
| block | `https://raw.githubusercontent.com/Cats-Team/AdRules/main/dns.txt` | 联网 | 230243 | 230243 | 441 |
| block | `https://raw.githubusercontent.com/easylist/easylistchina/master/eas...` | 联网 | 5531 | 5531 | 11257 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 97 | 97 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 147 | 147 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 194 | 194 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 512 | 512 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 299 | 299 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 364 | 364 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 540 | 540 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 399 | 399 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 374 | 374 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 463 | 463 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 54 | 54 | 0 |
| block | `https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adbloc...` | 联网 | 15401 | 15401 | 0 |
| block | `https://raw.githubusercontent.com/hoshsadiq/adblock-nocoin-list/mas...` | 联网 | 312 | 312 | 0 |
| block | `https://raw.githubusercontent.com/VirgilClyne/GetSomeFries/main/rul...` | 联网 | 64 | 64 | 0 |
| block | `本仓库自建 sources/custom/adblock.txt` | 本地 | 120 | 120 | 0 |
| block | `本仓库自建 sources/custom/stun.txt` | 本地 | 2 | 2 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 35 | 35 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 3 | 3 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 183 | 183 | 7 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 1156 | 1156 | 2 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 29 | 29 | 2 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 69 | 69 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 24 | 24 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 695 | 695 | 8 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 9 | 9 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 40 | 40 | 6 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 33 | 33 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 570 | 570 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 4 | 4 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 29 | 29 | 0 |
| proxy | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 31 | 31 | 0 |
| proxy | `本仓库自建 sources/custom/ai.txt` | 本地 | 2 | 2 | 0 |
| proxy | `本仓库自建 sources/custom/streaming.txt` | 本地 | 0 | 0 | 0 |
| proxy | `本仓库自建 sources/custom/game.txt` | 本地 | 1 | 1 | 0 |
| proxy | `本仓库自建 sources/custom/global.txt` | 本地 | 0 | 0 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 1559 | 1559 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 3689 | 3689 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 371 | 371 | 2 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 330 | 330 | 2 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 249 | 249 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 256 | 256 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 251 | 251 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 146 | 146 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 123 | 123 | 10 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 4 | 4 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 7 | 7 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 3 | 3 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 13 | 13 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 20 | 20 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 58 | 58 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 18 | 18 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 22 | 22 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 38 | 38 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 83 | 83 | 0 |
| direct | `https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/mast...` | 联网 | 34 | 34 | 0 |
| direct | `本仓库自建 sources/custom/apple.txt` | 本地 | 1 | 1 | 0 |
| direct | `本仓库自建 sources/custom/cn.txt` | 本地 | 3 | 3 | 0 |

## 三、不兼容规则跳过明细

**Quantumult X**

- `proxy` · IP-ASN 无法无损转换 × 7
- `block` · DOMAIN-WILDCARD 无法无损转换 × 1
- `direct` · IP-ASN 无法无损转换 × 1

**Loon**

- `proxy` · IP-ASN 无法无损转换 × 7
- `block` · DOMAIN-WILDCARD 无法无损转换 × 1
- `direct` · IP-ASN 无法无损转换 × 1

**Shadowrocket**

- `proxy` · IP-ASN 无法无损转换 × 7
- `block` · DOMAIN-WILDCARD 无法无损转换 × 1
- `direct` · IP-ASN 无法无损转换 × 1

## 四、解析告警

- ⚠️ 跨分类去重：剔除 3 条同组内被前面分类完全覆盖的规则（whitelist→block、proxy→direct 各自独立，不影响各模块单独使用）

## 五、被跳过行样例

- `[block] hosts 本地条目，忽略 ⟵ 127.0.0.1  localhost`
- `[block] hosts 本地条目，忽略 ⟵ ::1  localhost`
- `[block] 非域名规则 ⟵ /^.+stat\.kugou\.com/`
- `[block] 非域名规则 ⟵ /^admarvel\./`
- `[block] 非域名规则 ⟵ /^admaster\./`
- `[block] 非域名规则 ⟵ /^adsage\./`
- `[block] 非域名规则 ⟵ /^adsensor\./`
- `[block] 非域名规则 ⟵ /^adservice\./`
- `[block] 非域名规则 ⟵ /^adsmogo\./`
- `[block] 非域名规则 ⟵ /^adsrvmedia\./`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*YouTubeMusic*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*com.google.ios.youtubemusic*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*youtube*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,YouTube*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,YouTubeMusic*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,com.google.ios.youtube*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,com.google.ios.youtubemusic*`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Argo*`
- `[proxy] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.netflix.mediaclient`
- `[proxy] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Spotify*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,TikTok*`
- `[direct] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.zhiliaoapp.musically`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,MicroMessenger*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,WeChat*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,*bili*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,Bilibili*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,bili*`
- `[direct] 暂不支持的规则类型 USER-AGENT ⟵ USER-AGENT,bili-inter*`
- `[direct] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.bilibili.app.blue`
- `[direct] 暂不支持的规则类型 PROCESS-NAME ⟵ PROCESS-NAME,com.bilibili.app.in`
