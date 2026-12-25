// @pipe-pmod 1 module
// Rule Hub · 仅拦截 · Pipe 子模块
// 由 rule-hub 自动生成，请勿手改；要改请改 sources/
// 规则来源：juzi1425/jushenghuainan
export default {
  meta: {
    name: "Rule Hub · 仅拦截",
    desc: "白名单放行 + STUN + 去广告拦截；规则来自 juzi1425/jushenghuainan。",
  },
  settings: {
    whitelist_policy: { type: "policy", title: "个人白名单", default: "DIRECT" },
    block_policy: { type: "policy", title: "拦截（STUN + 去广告）", default: "REJECT" },
  },
  configure(ctx) {
    ctx.ruleSet("rh-whitelist", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/whitelist.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-block", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/surge/domainset/block.list", format: "domain-set", refresh: "24h" });
    ctx.ruleSet("rh-block-rules", { url: "https://raw.githubusercontent.com/juzi1425/jushenghuainan/main/dist/pipe/ruleset/block.list", format: "surge", refresh: "24h" });
    ctx.rules([
      { match: "RULE-SET,rh-whitelist", policy: ctx.settings.whitelist_policy },
      { match: "RULE-SET,rh-block", policy: ctx.settings.block_policy },
      { match: "RULE-SET,rh-block-rules", policy: ctx.settings.block_policy },
    ]);
  },
};
