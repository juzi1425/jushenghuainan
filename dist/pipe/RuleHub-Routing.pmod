// @pipe-pmod 1 module
// Rule Hub · 仅分流 · Pipe 子模块
// 由 rule-hub 自动生成，请勿手改；要改请改 sources/
// 规则来源：juzi1425/jushenghuainan
export default {
  meta: {
    name: "Rule Hub · 仅分流",
    desc: "海外代理 → 直连（AI / 流媒体 / 游戏 / Apple / 国内）；规则来自 juzi1425/jushenghuainan。",
  },
  settings: {
    proxy_policy: { type: "policy", title: "海外代理", default: "Proxy" },
    direct_policy: { type: "policy", title: "直连（Apple + 国内）", default: "DIRECT" },
  },
  configure(ctx) {
    ctx.ruleSet("rh-proxy", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/proxy.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-proxy-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/proxy.list", format: "surge", refresh: "24h" });
    ctx.ruleSet("rh-direct", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/direct.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-direct-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/direct.list", format: "surge", refresh: "24h" });
    ctx.rules([
      { match: "RULE-SET,rh-proxy", policy: ctx.settings.proxy_policy },
      { match: "RULE-SET,rh-proxy-rules", policy: ctx.settings.proxy_policy },
      { match: "RULE-SET,rh-direct", policy: ctx.settings.direct_policy },
      { match: "RULE-SET,rh-direct-rules", policy: ctx.settings.direct_policy },
      // 触发 Pipe 加载 IP-ASN 数据库；这条 ASN 本来就在代理规则集里
      { match: "IP-ASN,20473", policy: ctx.settings.proxy_policy, noResolve: true },
    ]);
  },
};
