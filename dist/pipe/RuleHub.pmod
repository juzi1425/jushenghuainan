// @pipe-pmod 1 module
// Rule Hub · 全量 · Pipe 子模块
// 由 rule-hub 自动生成，请勿手改；要改请改 sources/
// 规则来源：juzi1425/jushenghuainan
export default {
  meta: {
    name: "Rule Hub · 全量",
    desc: "白名单 → 拦截（STUN + 去广告）→ 海外代理 → 直连；规则来自 juzi1425/jushenghuainan。",
  },
  settings: {
    whitelist_policy: { type: "policy", title: "个人白名单", default: "DIRECT" },
    block_policy: { type: "policy", title: "拦截（STUN + 去广告）", default: "REJECT" },
    proxy_policy: { type: "policy", title: "海外代理", default: "Proxy" },
    direct_policy: { type: "policy", title: "直连（Apple + 国内）", default: "DIRECT" },
  },
  configure(ctx) {
    ctx.ruleSet("rh-whitelist", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/whitelist.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-block", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/block.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-block-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/block.list", format: "surge", refresh: "24h" });
    ctx.ruleSet("rh-proxy", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/proxy.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-proxy-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/proxy.list", format: "surge", refresh: "24h" });
    ctx.ruleSet("rh-direct", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/direct.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-direct-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/direct.list", format: "surge", refresh: "24h" });
    ctx.rules([
      { match: "RULE-SET,rh-whitelist", policy: ctx.settings.whitelist_policy },
      { match: "RULE-SET,rh-block", policy: ctx.settings.block_policy },
      { match: "RULE-SET,rh-block-rules", policy: ctx.settings.block_policy },
      { match: "RULE-SET,rh-proxy", policy: ctx.settings.proxy_policy },
      { match: "RULE-SET,rh-proxy-rules", policy: ctx.settings.proxy_policy },
      { match: "RULE-SET,rh-direct", policy: ctx.settings.direct_policy },
      { match: "RULE-SET,rh-direct-rules", policy: ctx.settings.direct_policy },
      // 触发 Pipe 加载 IP-ASN 数据库；这条 ASN 本来就在代理规则集里
      { match: "IP-ASN,20473", policy: ctx.settings.proxy_policy, noResolve: true },
    ]);
  },
};
