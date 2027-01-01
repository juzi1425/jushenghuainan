#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rule-hub · 个人分流与去广告规则总仓库 · 构建脚本

设计目标
--------
1. 单一数据源：sources/config.yaml + sources/custom/*.txt + sources/whitelist.txt
2. 纯标准库：不需要 pip install，GitHub Actions 里 python3 scripts/build.py 直接跑
3. 抗上游故障：缓存回退 + 数量暴跌熔断，绝不把已有规则清空
4. 多平台输出：Surge / Mihomo / Quantumult X / Loon / Shadowrocket
5. 幂等输出：规则没变时产物逐字节不变，git diff 为空

用法
----
    python3 scripts/build.py              # 正常构建（联网拉上游）
    python3 scripts/build.py --offline    # 只用 .cache 里的上游快照，适合本地调试
    python3 scripts/build.py --check      # 只解析不写盘，用于自检
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------- 路径常量

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "sources"
CUSTOM_DIR = SOURCES_DIR / "custom"
DIST_DIR = ROOT / "dist"
CACHE_DIR = ROOT / ".cache"
UPSTREAM_CACHE = CACHE_DIR / "upstream"
CACHE_META_PATH = CACHE_DIR / "meta.json"
BUILD_STATE_PATH = DIST_DIR / ".buildhash"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 rule-hub-builder/1.0"
)
TIMEOUT = 25
RETRIES = 3

# ---------------------------------------------------------------- 规则类型

DOMAIN_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-WILDCARD", "DOMAIN-KEYWORD"}
IP_TYPES = {"IP-CIDR", "IP-CIDR6", "GEOIP", "IP-ASN"}

# 输出时的稳定排序权重（先精准、后宽泛）
TYPE_RANK = {
    "DOMAIN": 10,
    "DOMAIN-SUFFIX": 20,
    "DOMAIN-WILDCARD": 30,
    "DOMAIN-KEYWORD": 40,
    "IP-CIDR": 60,
    "IP-CIDR6": 61,
    "GEOIP": 70,
    "IP-ASN": 71,
    "DEST-PORT": 80,
    "SRC-PORT": 81,
    "PROTOCOL": 82,
    "PROCESS-NAME": 90,
    "USER-AGENT": 91,
    "URL-REGEX": 92,
}

# 源文件里可能出现在「值」后面的策略名，解析时一律剥掉
POLICY_TOKENS = {
    "DIRECT", "REJECT", "REJECT-TINYGIF", "REJECT-DROP", "REJECT-NO-DROP",
    "REJECT-200", "REJECT-IMG", "REJECT-VIDEO", "REJECT-DICT", "REJECT-ARRAY",
    "PROXY", "PASS", "BLOCK",
}

# 合法修饰符，保留；其余尾部 token 视为策略名丢弃
OPTION_TOKENS = {
    "no-resolve", "extended-matching", "pre-matching",
    "force-remote-dns", "dns-failed", "include-children",
}

QX_TYPE_MAP = {
    "HOST": "DOMAIN",
    "HOST-SUFFIX": "DOMAIN-SUFFIX",
    "HOST-KEYWORD": "DOMAIN-KEYWORD",
    "IP6-CIDR": "IP-CIDR6",
    "IP-CIDR": "IP-CIDR",
    "GEOIP": "GEOIP",
}

# 各平台能吃下的规则类型（不支持的会被跳过并写进报告，绝不硬塞）
PLATFORM_SUPPORT = {
    "mihomo_domain": {"DOMAIN", "DOMAIN-SUFFIX"},
    "mihomo_classical": {
        "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
        "IP-CIDR", "IP-CIDR6", "GEOIP", "IP-ASN",
    },
    "quanx": {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6", "GEOIP"},
    "loon": {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6", "GEOIP"},
    "shadowrocket": {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6", "GEOIP"},
    "surge": set(TYPE_RANK.keys()),
}

PLATFORM_LABEL = {
    "surge": "Surge",
    "mihomo": "Mihomo / Clash",
    "quanx": "Quantumult X",
    "loon": "Loon",
    "shadowrocket": "Shadowrocket",
}

# 域名合法性
_LABEL = r"[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?"
DOMAIN_RE = re.compile(rf"^(?=.{{1,253}}$)(?:{_LABEL}\.)+[a-z][a-z0-9-]{{0,61}}[a-z0-9]$")
TLD_SUFFIX_RE = re.compile(r"^[a-z][a-z0-9-]{1,62}$")
IPV4_CIDR_RE = re.compile(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(/\d{1,2})?$")
IPV6_CIDR_RE = re.compile(r"^[0-9a-f:]+(/\d{1,3})?$")


class BuildError(Exception):
    """构建致命错误：直接中止，不写任何产物。"""


class Skip(Exception):
    """单行规则无法处理：跳过并记录原因。"""

    def __init__(self, reason: str, line: str = "") -> None:
        super().__init__(reason)
        self.reason = reason
        self.line = line


# ---------------------------------------------------------------- 日志

def log(msg: str = "") -> None:
    print(msg, flush=True)


def warn(msg: str) -> None:
    print(f"::warning::{msg}", flush=True)


def fail(msg: str) -> None:
    print(f"::error::{msg}", flush=True)


# ---------------------------------------------------------------- 时间

_TZ_OFFSETS = {"Asia/Shanghai": 8, "UTC": 0}


def tzinfo_from_name(name: str) -> timezone:
    hours = _TZ_OFFSETS.get(name, 8)
    return timezone(timedelta(hours=hours))


def now_in(name: str) -> datetime:
    return datetime.now(tz=tzinfo_from_name(name))


# ---------------------------------------------------------------- 极简 YAML

def _strip_comment(line: str) -> str:
    out = []
    quote = None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
    return "".join(out)


def _cast(value: str):
    v = value.strip()
    if v == "[]":
        return []
    if v == "{}":
        return {}
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    low = v.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "none", "~", ""):
        return None
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    if re.fullmatch(r"-?\d+\.\d+", v):
        return float(v)
    return v


def load_yaml(text: str) -> dict:
    """只支持本项目 config.yaml 用到的 YAML 子集：映射 / 列表 / 标量。"""
    rows: List[Tuple[int, str]] = []
    for raw in text.splitlines():
        s = _strip_comment(raw).rstrip()
        if not s.strip():
            continue
        indent = len(s) - len(s.lstrip(" "))
        rows.append((indent, s.strip()))

    pos = 0
    total = len(rows)

    def parse_block(indent: int):
        if pos < total and rows[pos][0] == indent and rows[pos][1].startswith("-"):
            return parse_list(indent)
        return parse_map(indent)

    def parse_map(indent: int) -> dict:
        nonlocal pos
        out: dict = {}
        while pos < total and rows[pos][0] == indent and not rows[pos][1].startswith("-"):
            content = rows[pos][1]
            if ":" not in content:
                pos += 1
                continue
            key, _, rest = content.partition(":")
            key = key.strip()
            rest = rest.strip()
            pos += 1
            if rest:
                out[key] = _cast(rest)
            elif pos < total and rows[pos][0] > indent:
                out[key] = parse_block(rows[pos][0])
            else:
                out[key] = None
        return out

    def parse_list(indent: int) -> list:
        nonlocal pos
        out: list = []
        while pos < total and rows[pos][0] == indent and rows[pos][1].startswith("-"):
            content = rows[pos][1][1:].strip()
            pos += 1
            if not content:
                if pos < total and rows[pos][0] > indent:
                    out.append(parse_block(rows[pos][0]))
                else:
                    out.append(None)
                continue
            if ":" not in content:
                out.append(_cast(content))
                continue
            key, _, rest = content.partition(":")
            key = key.strip()
            rest = rest.strip()
            item: dict = {}
            if rest:
                item[key] = _cast(rest)
            elif pos < total and rows[pos][0] > indent:
                item[key] = parse_block(rows[pos][0])
            else:
                item[key] = None
            while pos < total and rows[pos][0] > indent and not rows[pos][1].startswith("-"):
                k2, _, r2 = rows[pos][1].partition(":")
                k2 = k2.strip()
                r2 = r2.strip()
                pos += 1
                if r2:
                    item[k2] = _cast(r2)
                elif pos < total and rows[pos][0] > indent:
                    item[k2] = parse_block(rows[pos][0])
                else:
                    item[k2] = None
            out.append(item)
        return out

    result = parse_block(0)
    if not isinstance(result, dict):
        raise BuildError("config.yaml 顶层必须是映射（key: value）")
    return result


# ---------------------------------------------------------------- 网络

def cache_file(url: str) -> Path:
    return UPSTREAM_CACHE / (hashlib.sha1(url.encode("utf-8")).hexdigest() + ".txt")


def decode_bytes(raw: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def check_payload(url: str, text: str) -> None:
    """严防把 404 页面 / HTML 当成规则解析。"""
    if len(text.strip()) < 32:
        raise BuildError(f"内容过短（{len(text.strip())} 字节）")
    head = text[:4000].lower()
    for sig in ("<!doctype html", "<html", "<head>", "<body", "<title>", "404: not found", "404 not found"):
        if sig in head:
            raise BuildError("返回内容疑似 HTML / 错误页")


def fetch_text(url: str, offline: bool = False) -> Tuple[str, str]:
    """返回 (文本, 来源标记)。来源：network / cache / cache-stale"""
    cf = cache_file(url)
    if offline:
        if cf.exists():
            return cf.read_text(encoding="utf-8"), "cache"
        raise BuildError(f"离线模式下缺少缓存：{url}")

    last_err: Optional[Exception] = None
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": USER_AGENT, "Accept": "text/plain,*/*"},
            )
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                status = getattr(resp, "status", 200) or 200
                if status != 200:
                    raise BuildError(f"HTTP {status}")
                raw = resp.read()
            text = decode_bytes(raw)
            check_payload(url, text)
            # 不在这里写缓存：等整轮校验（解析出规则数 > 0、条数份额暴跌检查）通过后，
            # 由 main() 统一写回，避免坏内容把最后一份好缓存顶掉。
            return text, "network"
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < RETRIES:
                time.sleep(2 * attempt)

    if cf.exists():
        warn(f"上游拉取失败，已回退本地缓存：{url} —— {last_err}")
        return cf.read_text(encoding="utf-8"), "cache-stale"

    raise BuildError(f"上游拉取失败且无可用缓存：{url} —— {last_err}")


# ---------------------------------------------------------------- 规则模型

@dataclass(frozen=True)
class Rule:
    type: str
    value: str
    opts: Tuple[str, ...] = ()

    def sort_key(self):
        return (TYPE_RANK.get(self.type, 99), self.type, self.value, self.opts)

    def to_line(self, with_opts: bool = True) -> str:
        parts = [self.type, self.value]
        if with_opts:
            parts.extend(self.opts)
        return ",".join(parts)


def valid_domain(value: str) -> bool:
    return bool(DOMAIN_RE.match(value))


def valid_suffix(value: str) -> bool:
    return bool(DOMAIN_RE.match(value)) or bool(TLD_SUFFIX_RE.match(value))


def valid_ipv4_cidr(value: str) -> bool:
    m = IPV4_CIDR_RE.match(value)
    if not m:
        return False
    for i in range(1, 5):
        if int(m.group(i)) > 255:
            return False
    if m.group(5):
        prefix = int(m.group(5)[1:])
        if prefix > 32:
            return False
    return True


def valid_ipv6_cidr(value: str) -> bool:
    if "/" in value:
        addr, _, prefix = value.partition("/")
        if not prefix.isdigit() or int(prefix) > 128:
            return False
    else:
        addr = value
    if addr.count(":") < 2:
        return False
    if not IPV6_CIDR_RE.match(addr):
        return False
    return True


def normalize_domain_token(token: str) -> Rule:
    """把裸域名 / .域名 / +.域名 / *.域名 归一成规则。"""
    t = token.strip().lower().rstrip(".")
    if not t:
        raise Skip("空域名")
    if t.startswith("+."):
        t = t[2:]
        if not valid_suffix(t):
            raise Skip(f"非法后缀 {t}")
        return Rule("DOMAIN-SUFFIX", t)
    if t.startswith("."):
        t = t.lstrip(".")
        if not valid_suffix(t):
            raise Skip(f"非法后缀 {t}")
        return Rule("DOMAIN-SUFFIX", t)
    if t.startswith("*."):
        t = t[2:]
        if not valid_suffix(t):
            raise Skip(f"非法后缀 {t}")
        return Rule("DOMAIN-SUFFIX", t)
    if "*" in t or "?" in t:
        return Rule("DOMAIN-WILDCARD", t)
    if not valid_domain(t):
        raise Skip(f"非法域名 {t}")
    return Rule("DOMAIN", t)


def split_tokens(line: str) -> List[str]:
    return [p.strip() for p in line.split(",")]


def extract_opts(tokens: Sequence[str]) -> Tuple[str, ...]:
    opts = []
    for tok in tokens:
        low = tok.lower()
        if low in OPTION_TOKENS:
            opts.append(low)
        elif low.startswith("update-interval="):
            opts.append(low)
    return tuple(sorted(set(opts)))


def parse_typed_rule(tokens: Sequence[str], line: str) -> Rule:
    """解析 `TYPE,value[,policy][,opts]`，自动剥离尾部策略名。"""
    raw_type = tokens[0].strip().upper()
    rtype = QX_TYPE_MAP.get(raw_type, raw_type)

    if rtype in ("AND", "OR", "NOT"):
        raise Skip("逻辑规则仅支持 Surge，已跳过")

    if rtype not in TYPE_RANK and rtype != "DOMAIN-SET":
        raise Skip(f"未知规则类型 {raw_type}")

    if len(tokens) < 2:
        raise Skip(f"{raw_type} 缺少取值")

    value = tokens[1].strip()
    rest = list(tokens[2:])

    # 尾部去掉策略名（保留合法修饰符）
    opts = extract_opts(rest)

    if rtype == "DOMAIN":
        v = value.lower().rstrip(".")
        if not valid_domain(v):
            raise Skip(f"非法域名 {v}")
        return Rule("DOMAIN", v)

    if rtype == "DOMAIN-SUFFIX":
        v = value.lower().rstrip(".").lstrip(".")
        if not valid_suffix(v):
            raise Skip(f"非法后缀 {v}")
        return Rule("DOMAIN-SUFFIX", v)

    if rtype == "DOMAIN-WILDCARD":
        v = value.lower().rstrip(".")
        if not v or " " in v:
            raise Skip(f"非法通配 {v}")
        return Rule("DOMAIN-WILDCARD", v)

    if rtype == "DOMAIN-KEYWORD":
        v = value.lower()
        if not v:
            raise Skip("空关键字")
        return Rule("DOMAIN-KEYWORD", v)

    if rtype == "IP-CIDR":
        v = value
        if not valid_ipv4_cidr(v):
            raise Skip(f"非法 IPv4 段 {v}")
        if "/" not in v:
            v = v + "/32"
        return Rule("IP-CIDR", v, opts)

    if rtype == "IP-CIDR6":
        v = value
        if not valid_ipv6_cidr(v):
            raise Skip(f"非法 IPv6 段 {v}")
        return Rule("IP-CIDR6", v, opts)

    if rtype == "GEOIP":
        v = value.upper()
        if not (len(v) == 2 and v.isalpha()) and v != "UNKNOWN":
            raise Skip(f"非法 GEOIP 值 {v}")
        return Rule("GEOIP", v, opts)

    if rtype == "IP-ASN":
        v = value.upper().replace("AS", "")
        if not v.isdigit():
            raise Skip(f"非法 ASN {value}")
        return Rule("IP-ASN", v, opts)

    raise Skip(f"暂不支持的规则类型 {raw_type}")


def parse_line(line: str) -> Optional[Rule]:
    """单行解析：自动识别多种来源格式。返回 None 表示注释/空行。"""
    text = line.strip()
    if not text:
        return None
    if text.startswith(("#", "//", ";")):
        return None

    # 支持行尾注释：" # ..." 或 "\t# ..."（行尾说明不影响规则本身）
    for sep in (" #", "\t#"):
        idx = text.find(sep)
        if idx != -1:
            text = text[:idx].strip()
    if not text:
        return None

    # AdGuard / ABP：||example.com^
    m = re.match(r"^\|\|([a-z0-9_.*-]+)\^?$", text, re.I)
    if m:
        return normalize_domain_token("." + m.group(1).lstrip("."))

    # Hosts：0.0.0.0 example.com
    m = re.match(r"^(?:0\.0\.0\.0|127\.0\.0\.1|::1)\s+(\S+)$", text)
    if m:
        host = m.group(1)
        if host.lower() in ("localhost", "localhost.localdomain", "broadcasthost"):
            raise Skip("hosts 本地条目，忽略")
        return normalize_domain_token(host)

    # 去掉 Clash YAML payload 的短横线（"- " 是两个字符）
    if text.startswith("- "):
        text = text[2:].strip()
    if text.startswith("*"):
        text = text[1:].strip()

    # Clash domain 写法：+.example.com
    if text.startswith("+"):
        return normalize_domain_token(text)

    tokens = split_tokens(text)
    if len(tokens) >= 2 and re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", tokens[0]):
        head = tokens[0].upper()
        if head in QX_TYPE_MAP or head in TYPE_RANK or head in ("AND", "OR", "NOT"):
            return parse_typed_rule(tokens, text)

    # 其余当作裸域名
    return normalize_domain_token(text)


def parse_document(text: str, where: str) -> Tuple[List[Rule], Dict[str, int], List[str]]:
    """解析整份上游/自定义文件，返回 (规则, 跳过统计, 跳过样例)。"""
    rules: List[Rule] = []
    skipped: Dict[str, int] = {}
    samples: List[str] = []

    in_payload = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^payload\s*:", line, re.I):
            in_payload = True
            continue
        if in_payload and line.startswith("- "):
            line = line[2:].strip()
        try:
            rule = parse_line(line)
        except Skip as exc:
            skipped[exc.reason] = skipped.get(exc.reason, 0) + 1
            if len(samples) < 8:
                samples.append(f"{exc.reason} ⟵ {line[:70]}")
            continue
        except Exception as exc:  # noqa: BLE001
            key = f"解析异常：{type(exc).__name__}"
            skipped[key] = skipped.get(key, 0) + 1
            if len(samples) < 8:
                samples.append(f"{key} ⟵ {line[:70]}")
            continue
        if rule is not None:
            rules.append(rule)

    return rules, skipped, samples


# ---------------------------------------------------------------- 压缩

def covered_by_suffix(domain: str, suffixes: Set[str], include_self: bool = True) -> bool:
    parts = domain.split(".")
    start = 0 if include_self else 1
    for i in range(start, len(parts)):
        if ".".join(parts[i:]) in suffixes:
            return True
    return False


def compress(rules: Sequence[Rule]) -> Tuple[List[Rule], int, int]:
    """精确去重 + 父域吸收。返回 (结果, 去重数, 吸收数)。"""
    seen: Set[Tuple[str, str, Tuple[str, ...]]] = set()
    unique: List[Rule] = []
    dup = 0
    for r in rules:
        key = (r.type, r.value, r.opts)
        if key in seen:
            dup += 1
            continue
        seen.add(key)
        unique.append(r)

    suffixes = {r.value for r in unique if r.type == "DOMAIN-SUFFIX"}
    kept: List[Rule] = []
    absorbed = 0
    for r in unique:
        if r.type == "DOMAIN" and covered_by_suffix(r.value, suffixes, include_self=True):
            absorbed += 1
            continue
        if r.type == "DOMAIN-SUFFIX" and covered_by_suffix(r.value, suffixes, include_self=False):
            absorbed += 1
            continue
        kept.append(r)

    kept.sort(key=lambda r: r.sort_key())
    return kept, dup, absorbed


# ---------------------------------------------------------------- 白名单

@dataclass
class Whitelist:
    exact: Set[str] = field(default_factory=set)
    suffix: Set[str] = field(default_factory=set)

    def __bool__(self) -> bool:
        return bool(self.exact or self.suffix)


def load_whitelist(path: Path) -> Tuple[Whitelist, Dict[str, int], List[str]]:
    wl = Whitelist()
    skipped: Dict[str, int] = {}
    samples: List[str] = []
    if not path.exists():
        return wl, skipped, samples
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = _strip_comment(raw).strip()
        if not line:
            continue
        try:
            rule = normalize_domain_token(line)
        except Skip as exc:
            skipped[exc.reason] = skipped.get(exc.reason, 0) + 1
            if len(samples) < 8:
                samples.append(f"{exc.reason} ⟵ {line[:70]}")
            continue
        if rule.type == "DOMAIN-SUFFIX":
            wl.suffix.add(rule.value)
        elif rule.type == "DOMAIN":
            wl.exact.add(rule.value)
        else:
            skipped["通配符白名单不支持"] = skipped.get("通配符白名单不支持", 0) + 1
    return wl, skipped, samples


def whitelist_covers(wl: Whitelist, domain: str) -> bool:
    if domain in wl.exact:
        return True
    return suffix_whitelist_covers(wl, domain)


def suffix_whitelist_covers(wl: Whitelist, domain: str) -> bool:
    """只有白名单的「后缀」条目能覆盖整段（含子域）。"""
    parts = domain.split(".")
    for i in range(len(parts)):
        if ".".join(parts[i:]) in wl.suffix:
            return True
    return False


def strip_whitelisted(rules: Sequence[Rule], wl: Whitelist) -> Tuple[List[Rule], int]:
    """编译期剔除：只删「被白名单完全覆盖」的拦截条目。

    如果拦截规则比白名单更宽（拦 .example.com 而白名单只放 api.example.com），
    这里刻意不删——交给运行时白名单文件在前面放行，避免把整片域放走。
    """
    if not wl:
        return list(rules), 0
    kept: List[Rule] = []
    removed = 0
    for r in rules:
        if r.type == "DOMAIN":
            covered = whitelist_covers(wl, r.value)
        elif r.type == "DOMAIN-SUFFIX":
            # 后缀拦截条目只能被「白名单后缀」覆盖：
            # 精确白名单 example.com 不应删掉 .example.com 整段（否则子域也被放走）。
            covered = suffix_whitelist_covers(wl, r.value)
        else:
            covered = False
        if covered:
            removed += 1
            continue
        kept.append(r)
    return kept, removed


# ---------------------------------------------------------------- 分类构建

@dataclass
class SourceInfo:
    url: str
    origin: str = ""
    parsed: int = 0
    unique: int = 0
    skipped: int = 0
    note: str = ""
    content: str = ""


def is_domainset_rule(rule: Rule) -> bool:
    """能否放进 Surge DOMAIN-SET（只有纯域名能进）。

    单标签后缀（如 .cn）刻意排除：DOMAIN-SET 里的 `.cn` 语义依赖实现，
    放进 RULE-SET 写成 `DOMAIN-SUFFIX,cn` 则是百分百无歧义的合法写法。
    """
    if rule.type == "DOMAIN":
        return True
    if rule.type == "DOMAIN-SUFFIX":
        return "." in rule.value
    return False


@dataclass
class CategoryResult:
    cid: str
    name: str
    policy: str
    arg: str
    adblock: bool
    rules: List[Rule] = field(default_factory=list)
    raw_total: int = 0
    parsed_total: int = 0
    dup: int = 0
    absorbed: int = 0
    wl_removed: int = 0
    sources: List[SourceInfo] = field(default_factory=list)
    skipped: Dict[str, int] = field(default_factory=dict)
    samples: List[str] = field(default_factory=list)
    guarded: List[Tuple[str, str]] = field(default_factory=list)
    cross_dup: int = 0

    @property
    def domain_rules(self) -> List[Rule]:
        return [r for r in self.rules if is_domainset_rule(r)]

    @property
    def other_rules(self) -> List[Rule]:
        return [r for r in self.rules if not is_domainset_rule(r)]


def merge_skips(target: Dict[str, int], extra: Dict[str, int]) -> None:
    for k, v in extra.items():
        target[k] = target.get(k, 0) + v


def apply_protect(
    rules: Sequence[Rule], protected: Sequence[str]
) -> Tuple[List[Rule], List[Tuple[str, str]]]:
    """受保护域名守卫。

    如果上游规则集里出现了能整体覆盖受保护域名的拦截规则（例如
    DOMAIN-SUFFIX,miwifi.com 会连带封掉 stun.miwifi.com 所在整域），
    就把那条宽泛规则剔掉，而不是让它把整片域一起打死。

    必须在 compress() **之前** 调用：否则父域压缩会先把精确条目吸收掉，
    再删掉宽泛规则，结果是两条都没了。
    """
    if not protected:
        return list(rules), []

    dangerous: Dict[str, str] = {}
    for raw in protected:
        domain = str(raw).strip().lower().lstrip(".")
        if not domain:
            continue
        parts = domain.split(".")
        for i in range(len(parts)):
            dangerous.setdefault(".".join(parts[i:]), domain)

    kept: List[Rule] = []
    hits: List[Tuple[str, str]] = []
    for r in rules:
        if r.type in ("DOMAIN", "DOMAIN-SUFFIX") and r.value in dangerous:
            hits.append((f"{r.type},{r.value}", dangerous[r.value]))
            continue
        kept.append(r)
    return kept, hits


# 只在「始终一起加载」的分类之间去重：
#   whitelist + block  → adblock-only 与 all-in-one 里都在
#   proxy + direct     → routing-only 与 all-in-one 里都在
# 跨组去重不安全：routing-only 不加载 block，被 block 遮蔽而删掉的条目会丢。
DEDUPE_GROUPS = (("whitelist", "block"), ("proxy", "direct"))


def dedupe_across_categories(results: List[CategoryResult]) -> int:
    """按分类优先级，把被同组前面分类完全覆盖的条目从后面分类里剔掉。

    只处理 DOMAIN / DOMAIN-SUFFIX；被前面覆盖的条目在运行时永远匹配不到，
    删掉不改变任何行为，只是让表更小、语义更干净。
    """
    total = 0
    for group in DEDUPE_GROUPS:
        seen_dom: Set[str] = set()
        seen_suf: Set[str] = set()
        for res in results:
            if res.cid not in group:
                continue
            kept: List[Rule] = []
            removed = 0
            for rule in res.rules:
                covered = False
                if rule.type == "DOMAIN":
                    covered = rule.value in seen_dom or covered_by_suffix(rule.value, seen_suf)
                elif rule.type == "DOMAIN-SUFFIX":
                    covered = covered_by_suffix(rule.value, seen_suf)
                if covered:
                    removed += 1
                    continue
                kept.append(rule)
            res.rules = kept
            res.cross_dup += removed
            total += removed
            for rule in kept:
                if rule.type == "DOMAIN":
                    seen_dom.add(rule.value)
                elif rule.type == "DOMAIN-SUFFIX":
                    seen_suf.add(rule.value)
    return total


def build_category(cat: dict, cfg: dict, wl: Whitelist, offline: bool) -> CategoryResult:
    cid = str(cat.get("id") or "").strip()
    if not cid:
        raise BuildError("config.yaml 里有分类缺少 id")
    result = CategoryResult(
        cid=cid,
        name=str(cat.get("name") or cid),
        policy=str(cat.get("policy") or "DIRECT"),
        arg=str(cat.get("arg") or ""),
        adblock=bool(cat.get("adblock")),
    )

    # 白名单分类：直接来自 sources/whitelist.txt
    if cid == "whitelist":
        for d in sorted(wl.exact):
            result.rules.append(Rule("DOMAIN", d))
        for d in sorted(wl.suffix):
            result.rules.append(Rule("DOMAIN-SUFFIX", d))
        result.rules.sort(key=lambda r: r.sort_key())
        result.raw_total = len(result.rules)
        result.parsed_total = len(result.rules)
        return result

    collected: List[Rule] = []

    for src in cat.get("sources") or []:
        url = str(src.get("url") or "").strip()
        if not url:
            continue
        info = SourceInfo(url=url)
        try:
            text, origin = fetch_text(url, offline=offline)
        except BuildError as exc:
            raise BuildError(f"[{cid}] {exc}") from exc
        info.origin = origin
        if origin == "network":
            info.content = text
        rules, skipped, samples = parse_document(text, url)
        info.parsed = len(rules)
        # 唯一规则数：用于条数暴跌熔断（否则上游把同一条重复 N 次就能绕过检查）
        info.unique = len({(r.type, r.value, r.opts) for r in rules})
        info.skipped = sum(skipped.values())
        if info.parsed == 0:
            raise BuildError(f"[{cid}] 上游解析结果为 0 条，已中止以防规则被清空：{url}")
        result.raw_total += len(rules)
        collected.extend(rules)
        merge_skips(result.skipped, skipped)
        for s in samples:
            if len(result.samples) < 10:
                result.samples.append(f"[{cid}] {s}")
        result.sources.append(info)

    custom_names = cat.get("custom")
    if custom_names:
        custom_paths = [CUSTOM_DIR / str(n) for n in custom_names]
    else:
        custom_paths = [CUSTOM_DIR / f"{cid}.txt"]

    for custom_path in custom_paths:
        if not custom_path.exists():
            continue
        text = custom_path.read_text(encoding="utf-8")
        rules, skipped, samples = parse_document(text, str(custom_path))
        result.raw_total += len(rules)
        collected.extend(rules)
        merge_skips(result.skipped, skipped)
        for s in samples:
            if len(result.samples) < 10:
                result.samples.append(f"[{cid}] {s}")
        result.sources.append(
            SourceInfo(
                url=f"本仓库自建 sources/custom/{custom_path.name}",
                origin="local",
                parsed=len(rules),
                unique=len({(r.type, r.value, r.opts) for r in rules}),
                skipped=sum(skipped.values()),
            )
        )

    result.parsed_total = len(collected)

    # ① 先过受保护域名守卫（必须在压缩前）
    #    只在「拦截类」分类上生效：放行/代理类里的同名规则是无害的，
    #    删了反而丢直连，等于帮倒忙。
    protected = [str(x) for x in (cfg.get("protect") or [])]
    is_blocking = result.adblock or result.policy.upper().startswith("REJECT")
    if is_blocking:
        collected, guarded = apply_protect(collected, protected)
        result.guarded = guarded

    # ② 再去重 + 父域吸收
    kept, dup, absorbed = compress(collected)
    result.dup = dup
    result.absorbed = absorbed

    if result.adblock:
        kept, removed = strip_whitelisted(kept, wl)
        result.wl_removed = removed

    result.rules = kept
    return result


# ---------------------------------------------------------------- 输出工具

def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ---------------------------------------------------------------- 来源与许可

GITHUB_RE = re.compile(
    r"(?:raw\.githubusercontent\.com|github\.com)/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"
)

MODIFY_NOTE = "已修改：去重 → 父域压缩 → 白名单剔除 → 格式转换"


def parse_github_repo(url: str) -> Optional[str]:
    """从规则集 URL 反推 owner/repo。"""
    match = GITHUB_RE.search(url or "")
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    return f"{owner}/{repo}"


def upstream_registry(cfg: dict) -> Dict[str, dict]:
    raw = cfg.get("upstreams") or {}
    return {str(k): (v if isinstance(v, dict) else {}) for k, v in raw.items()}


def upstream_license(reg: Dict[str, dict], repo: str) -> str:
    return str(reg.get(repo, {}).get("license") or "未声明")


def category_repos(c: CategoryResult) -> List[str]:
    seen: List[str] = []
    for s in c.sources:
        repo = parse_github_repo(s.url)
        if repo and repo not in seen:
            seen.append(repo)
    return seen


def category_provenance(c: CategoryResult, cfg: dict, date_str: str) -> List[str]:
    """产物头部的来源声明：GPL 要求标注「改过」和「改的日期」。"""
    reg = upstream_registry(cfg)
    lines: List[str] = []
    for repo in category_repos(c):
        lines.append(
            f"# 来源：{repo}（{upstream_license(reg, repo)}）· {MODIFY_NOTE} · 修改日期 {date_str}"
        )
    if any(s.origin == "local" for s in c.sources):
        for s in c.sources:
            if s.origin == "local":
                lines.append(f"# 来源：{s.url} · 修改日期 {date_str}")
    elif not category_repos(c):
        local_path = "sources/whitelist.txt" if c.cid == "whitelist" else f"sources/custom/{c.cid}.txt"
        lines.append(f"# 来源：本仓库自建 {local_path} · 修改日期 {date_str}")
    return lines


def build_credits(results: Sequence[CategoryResult], cfg: dict, date_str: str) -> str:
    reg = upstream_registry(cfg)
    usage: Dict[str, dict] = {}
    for c in results:
        for s in c.sources:
            repo = parse_github_repo(s.url)
            if not repo:
                continue
            entry = usage.setdefault(repo, {"cats": [], "count": 0})
            if c.cid not in entry["cats"]:
                entry["cats"].append(c.cid)
            entry["count"] += s.parsed

    lines = [
        "# 来源与致谢",
        "",
        "> 本文件由 `scripts/build.py` **自动生成，请勿手改**。",
        "> 新增上游时，请同时在 `sources/config.yaml` 的 `upstreams:` 里补一条元信息。",
        "",
        f"构建时间：`{date_str}`",
        "",
        "本仓库不生产规则内容，只做**聚合、清洗与格式转换**。",
        "以下上游的版权归各自作者所有，本仓库按各自许可证分发其衍生规则集。",
        "",
        "## 一、上游清单",
        "",
        "| 上游仓库 | 名称 | 作者 | 许可证 | LICENSE 原文 | 引用分类 | 解析条数 |",
        "|---|---|---|---|---|---|---:|",
    ]
    for repo in sorted(usage):
        meta = reg.get(repo, {})
        name = str(meta.get("name") or repo.split("/")[-1])
        author = str(meta.get("author") or repo.split("/")[0])
        lic = upstream_license(reg, repo)
        lic_url = str(meta.get("license_url") or f"https://github.com/{repo}")
        cats = "、".join(f"`{x}`" for x in usage[repo]["cats"])
        lines.append(
            f"| [{repo}](https://github.com/{repo}) | {name} | {author} | "
            f"{lic} | [原文]({lic_url}) | {cats} | {usage[repo]['count']} |"
        )

    unknown = [r for r in usage if r not in reg]
    if unknown:
        lines += ["", "⚠️ 以下上游尚未在 `config.yaml` 的 `upstreams:` 里登记，按「未声明」处理：", ""]
        for repo in unknown:
            lines.append(f"- `{repo}`")

    lines += [
        "",
        "## 二、各分类的许可证归属",
        "",
        "| 分类 | 产物前缀 | 血缘 | 适用许可证 |",
        "|---|---|---|---|",
    ]
    conflicts: List[str] = []
    for c in results:
        repos = category_repos(c)
        if not repos:
            lineage, lic = "本仓库自建", "GPL-3.0"
        else:
            parts = [f"{r.split('/')[-1]}（{upstream_license(reg, r)}）" for r in repos]
            lineage = " + ".join(parts)
            lics = {upstream_license(reg, r) for r in repos}
            if "GPL-3.0" in lics and "GPL-2.0" in lics:
                lic = "⚠️ 冲突（GPL-2.0 与 GPL-3.0 不可合并）"
                conflicts.append(c.cid)
            elif "GPL-3.0" in lics:
                lic = "GPL-3.0"
            elif "GPL-2.0" in lics:
                lic = "GPL-2.0"
            elif lics == {"MIT"}:
                lic = "MIT"
            else:
                lic = " + ".join(sorted(lics))
        lines.append(f"| {c.name} | `{c.cid}` | {lineage} | {lic} |")

    if conflicts:
        lines += [
            "",
            f"⚠️ 分类 `{'`, `'.join(conflicts)}` 同时包含 GPL-2.0 与 GPL-3.0 的上游，"
            "许可证冲突，必须拆分成不同分类或移除其中一个上游。",
        ]

    lines += [
        "",
        "## 三、修改声明",
        "",
        "上游规则集在本仓库构建时均被**修改**（GPL-2.0 §2(a) / GPL-3.0 §5(a) 要求标注）：",
        "",
        "1. 精确去重",
        "2. 父域吸收压缩（`.example.com` 吸收 `a.example.com`）",
        "3. 白名单剔除",
        "4. 格式转换（Surge DOMAIN-SET / RULE-SET、Mihomo YAML、Quantumult X filter、Loon、Shadowrocket）",
        "",
        "每份产物文件的头部都带来源与修改日期；逐次统计见 `dist/build-report.md`。",
        "",
        "## 四、许可证分区说明",
        "",
        "本仓库为**聚合分发（aggregate）**，不同产物文件适用不同许可证：",
        "",
        "- GPL-3.0 与 GPL-2.0 **互不兼容**，因此不会把这两类上游的规则合并进同一份产物文件；",
        "- MIT 与 GPL 兼容，可并入 GPL 产物；",
        "- 根目录 `LICENSE`（GPL-3.0）覆盖 `scripts/`、`sources/`、`templates/` 中的原创部分。",
        "",
        "## 五、权利声明",
        "",
        "本仓库不对任何上游规则内容主张著作权。",
        "若权利人认为本仓库的聚合方式不妥，请提交 Issue，会在 24 小时内移除相关分类或文件。",
        "",
        "## 六、随附许可证原文",
        "",
        "### MIT（anti-AD）",
        "",
        "```",
        "MIT License",
        "",
        "Copyright (c) 2017-2019 gently",
        "",
        "Permission is hereby granted, free of charge, to any person obtaining a copy",
        "of this software and associated documentation files (the \"Software\"), to deal",
        "in the Software without restriction, including without limitation the rights",
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell",
        "copies of the Software, and to permit persons to whom the Software is",
        "furnished to do so, subject to the following conditions:",
        "",
        "The above copyright notice and this permission notice shall be included in all",
        "copies or substantial portions of the Software.",
        "",
        "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR",
        "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,",
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE",
        "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER",
        "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,",
        "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE",
        "SOFTWARE.",
        "```",
        "",
        "### GPL-3.0（AWAvenue-Ads-Rule）",
        "",
        "全文见本仓库根目录 `LICENSE`。",
        "",
        "### GPL-2.0（ios_rule_script）",
        "",
        "全文见上游仓库：<https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE>。",
        "",
    ]
    return "\n".join(lines)


def surge_domain_lines(rules: Iterable[Rule]) -> List[str]:
    out = []
    for r in rules:
        if r.type == "DOMAIN":
            out.append(r.value)
        elif r.type == "DOMAIN-SUFFIX":
            out.append("." + r.value)
    return out


def surge_rule_lines(rules: Iterable[Rule], ip_no_resolve: bool) -> List[str]:
    out = []
    for r in rules:
        parts = [r.type, r.value]
        parts.extend(r.opts)
        if ip_no_resolve and r.type in IP_TYPES and "no-resolve" not in parts:
            parts.append("no-resolve")
        out.append(",".join(parts))
    return out


def mihomo_domain_lines(rules: Iterable[Rule]) -> List[str]:
    out = []
    for r in rules:
        if r.type == "DOMAIN":
            out.append(f'  - "{r.value}"')
        elif r.type == "DOMAIN-SUFFIX":
            out.append(f'  - "+.{r.value}"')
    return out


def mihomo_classical_lines(rules: Iterable[Rule], ip_no_resolve: bool) -> List[str]:
    out = []
    for r in rules:
        parts = [r.type, r.value]
        parts.extend(r.opts)
        if ip_no_resolve and r.type in IP_TYPES and "no-resolve" not in parts:
            parts.append("no-resolve")
        out.append('  - "' + ",".join(parts) + '"')
    return out


def quanx_lines(rules: Iterable[Rule]) -> List[str]:
    """QX 不支持 no-resolve，这里刻意不输出该修饰符。"""
    rev = {
        "DOMAIN": "HOST",
        "DOMAIN-SUFFIX": "HOST-SUFFIX",
        "DOMAIN-KEYWORD": "HOST-KEYWORD",
        "IP-CIDR": "IP-CIDR",
        "IP-CIDR6": "IP6-CIDR",
        "GEOIP": "GEOIP",
    }
    out = []
    for r in rules:
        head = rev.get(r.type)
        if not head:
            continue
        out.append(f"{head},{r.value}")
    return out


# ---------------------------------------------------------------- 模块

def module_arg_line(cats: Sequence[CategoryResult]) -> Tuple[str, str]:
    args = []
    descs = []
    for c in cats:
        if c.arg:
            args.append(f"{c.arg}:{c.policy}")
            descs.append(f"{c.name}={c.arg}")
    return ",".join(args), "；".join(descs)


def resource_url(cfg: dict, kind: str, cid: str) -> str:
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    sub = "domainset" if kind == "ds" else "ruleset"
    return f"https://raw.githubusercontent.com/{repo}/{branch}/dist/surge/{sub}/{cid}.list"


def split_supported(
    rules: Sequence[Rule],
    supported: Set[str],
    platform: str,
    cid: str,
    platform_skips: Dict[str, Dict[str, int]],
) -> List[Rule]:
    """挑出目标平台能无损转换的规则，其余按类型记进报告。"""
    ok: List[Rule] = []
    dropped: Dict[str, int] = {}
    for r in rules:
        if r.type in supported:
            ok.append(r)
        else:
            dropped[r.type] = dropped.get(r.type, 0) + 1
    for rtype, count in dropped.items():
        key = f"`{cid}` · {rtype} 无法无损转换"
        platform_skips[platform][key] = platform_skips[platform].get(key, 0) + count
    return ok


def build_module(
    kind: str,
    cats: Sequence[CategoryResult],
    cfg: dict,
    date_str: str,
) -> str:
    interval = int(cfg.get("update_interval") or 86400)
    args, args_desc = module_arg_line(cats)

    names = {
        "all": ("Rule Hub · 全量（分流 + 去广告）", "白名单 → 去广告 → 精准分流 → 宽泛兜底；不含 FINAL，不会截胡主配置。"),
        "adblock": ("Rule Hub · 仅拦截", "白名单放行 + STUN + 去广告拦截；不含 FINAL。"),
        "routing": ("Rule Hub · 仅分流", "AI / 流媒体 / 游戏 / Apple / 海外通用 / 国内直连；不含 FINAL。"),
    }
    title, desc = names[kind]

    lines: List[str] = [
        f"#!name={title}",
        f"#!desc={desc}",
        "#!category=分流规则",
    ]
    if args:
        lines.append(f"#!arguments={args}")
        lines.append(f"#!arguments-desc=按需改成你主配置里的策略组名。{args_desc}")
    # 官方 #!system 只定义单值（#!system=mac），多平台必须用 requirement 表达式
    lines.append("#!requirement=SYSTEM = 'iOS' || SYSTEM = 'macOS'")
    lines.append(f"#!date={date_str}")
    lines.append("")
    lines.append("# 由 rule-hub 自动生成，请勿手改")
    lines.append("# 优先级说明：模块 [Rule] 会被 Surge 插到主配置规则表的最顶端")
    _reg = upstream_registry(cfg)
    _repos: List[str] = []
    for _c in cats:
        for _r in category_repos(_c):
            if _r not in _repos:
                _repos.append(_r)
    if _repos:
        lines.append(
            "# 上游："
            + "、".join(f"{r}（{upstream_license(_reg, r)}）" for r in _repos)
            + " · 已修改（去重/父域压缩/白名单剔除/格式转换）"
        )
    lines.append("")
    lines.append("[Rule]")

    sections = {
        "whitelist": "① 个人白名单（最高优先级，防去广告误杀）",
        "block": "② 拦截：STUN 防泄露 + 去广告",
        "proxy": "③ 海外代理：AI / 流媒体 / 游戏 / 通用",
        "direct": "④ 直连：Apple + 国内",
    }

    emitted = 0
    for c in cats:
        ds = c.domain_rules
        rs = c.other_rules
        if not ds and not rs:
            continue
        policy = "{{{" + c.arg + "}}}" if c.arg else c.policy
        lines.append("")
        lines.append(f"# {sections.get(c.cid, c.name)}")
        if ds:
            lines.append(f"DOMAIN-SET,{resource_url(cfg, 'ds', c.cid)},{policy},update-interval={interval}")
            emitted += 1
        if rs:
            lines.append(f"RULE-SET,{resource_url(cfg, 'rs', c.cid)},{policy},update-interval={interval}")
            emitted += 1

    if emitted == 0:
        lines.append("# 本次构建没有任何分类产出规则")

    body = "\n".join(lines) + "\n"
    for raw in body.splitlines():
        if raw.strip().upper().startswith("FINAL"):
            raise BuildError("模块里出现了 FINAL 规则，违反红线（会截胡主配置兜底）")
    return body


def build_pipe_pmod(
    kind: str,
    cats: Sequence[CategoryResult],
    cfg: dict,
) -> str:
    """生成 Pipe 子模块（.pmod）。

    Pipe 的 ruleSets 可以直接读仓库的 domainset（format: domain-set）和
    ruleset（format: surge）；但 Pipe 没有 IP-CIDR6 规则类型（IP-CIDR 同时支持
    v4/v6），所以 ruleset 用 dist/pipe/ruleset 下的转换版。
    Pipe 的 IP-ASN 在下载规则集里要等 ASN 数据库加载；模块自身带一条 IP-ASN
    规则可触发加载（这里取 proxy 分类里本来就有的一个 ASN，行为不变）。
    """
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    base = f"https://raw.githubusercontent.com/{repo}/{branch}"
    interval = int(cfg.get("update_interval") or 86400)
    hours = max(1, interval // 3600)

    names = {
        "all": ("Rule Hub · 全量", "白名单 → 拦截（STUN + 去广告）→ 海外代理 → 直连"),
        "adblock": ("Rule Hub · 仅拦截", "白名单放行 + STUN + 去广告拦截"),
        "routing": ("Rule Hub · 仅分流", "海外代理 → 直连（AI / 流媒体 / 游戏 / Apple / 国内）"),
    }
    title, desc = names[kind]

    lines: List[str] = [
        "// @pipe-pmod 1 module",
        f"// {title} · Pipe 子模块",
        "// 由 rule-hub 自动生成，请勿手改；要改请改 sources/",
        f"// 规则来源：{repo}",
        "export default {",
        "  meta: {",
        f'    name: "{title}",',
        f'    desc: "{desc}；规则来自 {repo}。",',
        "  },",
        "  settings: {",
    ]
    for c in cats:
        if c.arg:
            lines.append(
                f'    {c.arg}: {{ type: "policy", title: "{c.name}", default: "{c.policy}" }},'
            )
    lines.extend(["  },", "  configure(ctx) {"])

    for c in cats:
        if c.domain_rules:
            lines.append(
                f'    ctx.ruleSet("rh-{c.cid}", {{'
                f' url: "{base}/dist/surge/domainset/{c.cid}.list",'
                f' format: "domain-set", refresh: "{hours}h" }});'
            )
        if c.other_rules:
            lines.append(
                f'    ctx.ruleSet("rh-{c.cid}-rules", {{'
                f' url: "{base}/dist/pipe/ruleset/{c.cid}.list",'
                f' format: "surge", refresh: "{hours}h" }});'
            )

    lines.append("    ctx.rules([")
    for c in cats:
        policy = f"ctx.settings.{c.arg}" if c.arg else f'"{c.policy}"'
        if c.domain_rules:
            lines.append(
                f'      {{ match: "RULE-SET,rh-{c.cid}", policy: {policy} }},'
            )
        if c.other_rules:
            lines.append(
                f'      {{ match: "RULE-SET,rh-{c.cid}-rules", policy: {policy} }},'
            )

    # 触发 ASN 数据库加载：取 proxy 里本来就有的第一条 IP-ASN（不会改变行为）
    proxy = next((c for c in cats if c.cid == "proxy"), None)
    asn = None
    if proxy is not None:
        for r in proxy.other_rules:
            if r.type == "IP-ASN":
                asn = r.value
                break
    if asn and proxy is not None and proxy.arg:
        lines.append(
            f'      // 触发 Pipe 加载 IP-ASN 数据库；这条 ASN 本来就在代理规则集里'
        )
        lines.append(
                       f'      {{ match: "IP-ASN,{asn}", policy: ctx.settings.{proxy.arg}, noResolve: true }},'
        )

    lines.extend(["    ]);", "  },", "};", ""])
    return "\n".join(lines)


def build_reka_pool(
    kind: str,
    cats: Sequence[CategoryResult],
    cfg: dict,
) -> str:
    """生成 Reka 远程规则池（Rule Pool）YAML。

    Reka 的 Rule Pool 只包含 `schema-version` 与 `rules`（可带 `rule-sets`），
    故意不写 MATCH，由挂载它的主配置决定兜底。
    - domain 规则集直接读仓库的 dist/surge/domainset（前导 . 表示后缀）
    - classical 规则集直接读 dist/surge/ruleset（Surge 条件，一行一条）
    - proxy 目标写成插槽 `proxy`，由 Reka 挂载时绑定到你的代理组；
      whitelist / direct 用内置 `direct`，block 用内置 `reject`。
    """
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    base = f"https://raw.githubusercontent.com/{repo}/{branch}"
    interval = int(cfg.get("update_interval") or 86400)

    names = {
        "all": ("Rule Hub · 全量", "白名单 → 拦截（STUN + 去广告）→ 海外代理 → 直连"),
        "adblock": ("Rule Hub · 仅拦截", "白名单放行 + STUN + 去广告拦截"),
        "routing": ("Rule Hub · 仅分流", "海外代理 → 直连（AI / 流媒体 / 游戏 / Apple / 国内）"),
    }
    title, desc = names[kind]

    def target(c: CategoryResult) -> str:
        if c.cid == "block":
            return "reject"
        if c.cid == "proxy":
            return "proxy"
        return "direct"

    lines: List[str] = [
        f"# {title} · Reka Rule Pool",
        "# 由 rule-hub 自动生成，请勿手改；要改请改 sources/",
        f"# {desc}；规则来源：{repo}",
        "schema-version: 1",
        "rule-sets:",
    ]
    for c in cats:
        if c.domain_rules:
            lines.extend(
                [
                    f"  rh-{c.cid}:",
                    "    behavior: domain",
                    f"    url: {base}/dist/surge/domainset/{c.cid}.list",
                    f"    interval: {interval}",
                ]
            )
        if c.other_rules:
            lines.extend(
                [
                    f"  rh-{c.cid}-rules:",
                    "    behavior: classical",
                    f"    url: {base}/dist/surge/ruleset/{c.cid}.list",
                    f"    interval: {interval}",
                ]
            )

    lines.append("rules:")
    for c in cats:
        t = target(c)
        if c.domain_rules:
            lines.append(f"  - RULE-SET, rh-{c.cid}, {t}")
        if c.other_rules:
            lines.append(f"  - RULE-SET, rh-{c.cid}-rules, {t}")
    lines.append("")
    return "\n".join(lines)


def build_reka_module(
    kind: str,
    cats: Sequence[CategoryResult],
    cfg: dict,
) -> str:
    """生成 Reka 原生模块（.rkmod）。

    Reka 的模块必须带 `kind: module`；只写规则池的字段（schema-version + rules）
    会被模块导入器当成“未知模块字段”。模块规则会排在主配置规则之前，
    等价于 Surge 模块。四个分类各留一个 policy 参数，默认值对齐 Surge 模块。
    """
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    base = f"https://raw.githubusercontent.com/{repo}/{branch}"

    names = {
        "all": ("Rule Hub · 全量（分流 + 去广告）", "白名单 → 拦截（STUN + 去广告）→ 海外代理 → 直连"),
        "adblock": ("Rule Hub · 仅拦截", "白名单放行 + STUN + 去广告拦截"),
        "routing": ("Rule Hub · 仅分流", "海外代理 → 直连（AI / 流媒体 / 游戏 / Apple / 国内）"),
    }
    title, desc = names[kind]
    mod_id = {
        "all": "juzi1425.rulehub",
        "adblock": "juzi1425.rulehub-adblock",
        "routing": "juzi1425.rulehub-routing",
    }[kind]

    def default_policy(c: CategoryResult) -> str:
        if c.cid == "block":
            return "reject"
        if c.cid == "proxy":
            return "Proxy"
        return "direct"

    lines: List[str] = [
        f"# {title} · Reka Module (.rkmod)",
        "# 由 rule-hub 自动生成，请勿手改；要改请改 sources/",
        f"# {desc}；规则来源：{repo}",
        "schema-version: 1",
        "kind: module",
        "meta:",
        f"  id: {mod_id}",
        f"  name: {title}",
        f'  description: "{desc}；规则来自 {repo}。"',
        "  version: 1.0.0",
        "  author: juzi1425",
        f"  homepage: https://github.com/{repo}",
    ]

    lines.append("arguments:")
    for c in cats:
        if not c.arg:
            continue
        label = {"whitelist": "白名单策略", "block": "拦截策略", "proxy": "代理策略", "direct": "直连策略"}.get(c.cid, c.name)
        lines.extend(
            [
                f"  {c.arg.replace('_', '-')}:",
                "    type: policy",
                f"    default: {default_policy(c)}",
                f"    label: {label}",
            ]
        )

    lines.append("rule-sets:")
    for c in cats:
        if c.domain_rules:
            lines.extend(
                [
                    f"  rh-{c.cid}:",
                    "    behavior: domain",
                    f"    url: {base}/dist/surge/domainset/{c.cid}.list",
                ]
            )
        if c.other_rules:
            lines.extend(
                [
                    f"  rh-{c.cid}-rules:",
                    "    behavior: classical",
                    f"    url: {base}/dist/surge/ruleset/{c.cid}.list",
                ]
            )

    lines.append("rules:")
    for c in cats:
        if c.arg:
            policy = "$arg." + c.arg.replace("_", "-")
        else:
            policy = default_policy(c)
        if c.domain_rules:
            lines.extend([f"  - match: RULE-SET, rh-{c.cid}", f"    policy: {policy}"])
        if c.other_rules:
            lines.extend([f"  - match: RULE-SET, rh-{c.cid}-rules", f"    policy: {policy}"])
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- 报告

def human_size(n: int) -> str:
    return f"{n:,}"


def write_report(
    cats: Sequence[CategoryResult],
    cfg: dict,
    date_str: str,
    platform_skips: Dict[str, Dict[str, int]],
    alerts: Sequence[str],
) -> str:
    lines: List[str] = []
    lines.append("# 构建报告")
    lines.append("")
    lines.append(f"- 构建时间：`{date_str}`")
    lines.append(f"- 仓库：`{cfg.get('repo')}` / 分支 `{cfg.get('branch')}`")
    lines.append(f"- 上游更新间隔：{cfg.get('update_interval')} 秒")
    lines.append("")

    total_final = sum(len(c.rules) for c in cats)
    lines.append(f"**最终规则总数：{human_size(total_final)} 条**")
    lines.append("")

    lines.append("## 一、分类总览")
    lines.append("")
    lines.append("| 分类 | 默认策略 | 上游条数 | 去重 | 父域吸收 | 白名单剔除 | 跨分类 | 域名条目 | 其它条目 | 最终 |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for c in cats:
        lines.append(
            f"| {c.name} `{c.cid}` | {c.policy} | {c.raw_total} | {c.dup} | "
            f"{c.absorbed} | {c.wl_removed} | {c.cross_dup} | {len(c.domain_rules)} | "
            f"{len(c.other_rules)} | **{len(c.rules)}** |"
        )
    lines.append("")

    lines.append("## 二、上游拉取状态")
    lines.append("")
    lines.append("| 分类 | 来源 | 状态 | 解析条数 | 唯一 | 跳过 |")
    lines.append("|---|---|---|---:|---:|---:|")
    origin_label = {"network": "联网", "cache": "缓存（离线）", "cache-stale": "⚠️ 缓存（上游失败）", "local": "本地"}
    for c in cats:
        for s in c.sources:
            short = s.url if len(s.url) <= 70 else s.url[:67] + "..."
            status = origin_label.get(s.origin, s.origin)
            lines.append(f"| {c.cid} | `{short}` | {status} | {s.parsed} | {s.unique} | {s.skipped} |")
    lines.append("")

    lines.append("## 三、不兼容规则跳过明细")
    lines.append("")
    any_skip = False
    for platform, reasons in platform_skips.items():
        if not reasons:
            continue
        any_skip = True
        lines.append(f"**{PLATFORM_LABEL.get(platform, platform)}**")
        lines.append("")
        for reason, count in sorted(reasons.items(), key=lambda kv: -kv[1]):
            lines.append(f"- {reason} × {count}")
        lines.append("")
    if not any_skip:
        lines.append("本次构建没有规则被跳过，所有条目均可无损转换。")
        lines.append("")

    lines.append("## 四、解析告警")
    lines.append("")
    if alerts:
        for a in alerts:
            lines.append(f"- ⚠️ {a}")
    else:
        lines.append("无")
    lines.append("")

    samples: List[str] = []
    for c in cats:
        samples.extend(c.samples)
    if samples:
        lines.append("## 五、被跳过行样例")
        lines.append("")
        for s in samples[:30]:
            lines.append(f"- `{s}`")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------- 主流程

def selftest() -> None:
    """两条回归断言：每次构建都会跑，失败即中止。"""
    # ① 精确白名单只能删同名精确条目，不能删后缀拦截
    wl = Whitelist(exact={"example.com"})
    kept, removed = strip_whitelisted(
        [Rule("DOMAIN", "example.com"), Rule("DOMAIN-SUFFIX", "example.com")], wl
    )
    if removed != 1 or [r.type for r in kept] != ["DOMAIN-SUFFIX"]:
        raise BuildError("自检失败：精确白名单误删了后缀拦截")

    # ② 跨分类去重不得跨越「仅分流」模块的分组边界
    whitelist = CategoryResult("whitelist", "w", "DIRECT", "", False)
    block = CategoryResult("block", "b", "REJECT", "", True,
                           rules=[Rule("DOMAIN-SUFFIX", "ads.example.com")])
    proxy = CategoryResult("proxy", "p", "Proxy", "", False,
                           rules=[Rule("DOMAIN", "ads.example.com")])
    direct = CategoryResult("direct", "d", "DIRECT", "", False)
    removed2 = dedupe_across_categories([whitelist, block, proxy, direct])
    if removed2 != 0 or not proxy.rules:
        raise BuildError("自检失败：跨分类去重跨越了分组边界")

    # ③ "- " 前缀只应去掉两个字符，不能把域名开头也截掉
    r = parse_line("- sample.example.org")
    if r is None or r.value != "sample.example.org":
        raise BuildError("自检失败：- 前缀解析截断错误")
    parsed, _, _ = parse_document("payload:\n  - sample.example.org\n", "selftest")
    if len(parsed) != 1 or parsed[0].value != "sample.example.org":
        raise BuildError("自检失败：payload 段的 - 前缀解析错误")

    # ④ verify_outputs 必须校验「传入的目录」（暂存），不能回退去读旧 dist
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        test_dir = Path(tmp)
        test_cfg = {"repo": "SELFTEST/REPO", "branch": "main"}
        (test_dir / "surge").mkdir(parents=True)
        (test_dir / "surge" / "all.sgmodule").write_text(
            "DOMAIN-SET,https://raw.githubusercontent.com/SELFTEST/REPO/main/"
            "dist/surge/domainset/whitelist.list,DIRECT\n",
            encoding="utf-8",
        )
        try:
            verify_outputs(test_dir, test_cfg)
        except BuildError:
            pass
        else:
            raise BuildError("自检失败：verify_outputs 没有发现暂存目录缺文件")

        (test_dir / "surge" / "domainset").mkdir(parents=True)
        (test_dir / "surge" / "domainset" / "whitelist.list").write_text(
            "example.com\n", encoding="utf-8"
        )
        verify_outputs(test_dir, test_cfg)


def load_config(path: Path) -> dict:
    if not path.exists():
        raise BuildError(f"找不到配置文件：{path}")
    return load_yaml(path.read_text(encoding="utf-8"))


def compute_state_hash(cats: Sequence[CategoryResult], cfg: dict) -> str:
    digest = hashlib.sha256()
    for c in cats:
        digest.update(c.cid.encode("utf-8"))
        digest.update(c.policy.encode("utf-8"))
        for r in c.rules:
            digest.update(("%s|%s|%s\n" % (r.type, r.value, ",".join(r.opts))).encode("utf-8"))
    digest.update(
        json.dumps(
            {
                "repo": cfg.get("repo"),
                "branch": cfg.get("branch"),
                "interval": cfg.get("update_interval"),
                "ip_no_resolve": cfg.get("ip_no_resolve"),
            },
            sort_keys=True,
        ).encode("utf-8")
    )
    return digest.hexdigest()


def read_previous_state() -> dict:
    if BUILD_STATE_PATH.exists():
        try:
            return json.loads(BUILD_STATE_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def verify_outputs(dist_dir: Path, cfg: dict) -> None:
    """校验产物自洽：Surge 模块与 Mihomo providers 引用的本仓库文件必须存在且至少一条有效规则。

    只检查本次新生成的工作区产物，不去请求 main 上的 Raw（可能还是上一版）。
    """
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    prefix = f"https://raw.githubusercontent.com/{repo}/{branch}/"
    problems: List[str] = []

    def resolve(url: str) -> Optional[Path]:
        url = url.strip().strip('"').strip("'")
        if not url.startswith(prefix):
            return None
        rel = url[len(prefix):]
        if not rel.startswith("dist/"):
            return None
        # 必须是本次生成的那个目录（暂存目录），不能是旧 dist
        return dist_dir / rel[len("dist/"):]

    def count_rules(path: Path, domain_set: bool) -> int:
        n = 0
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or line == "payload:":
                continue
            if line.startswith("- "):
                line = line[2:].strip().strip('"').strip("'")
            if domain_set:
                n += 1
            elif line.split(",")[0] in TYPE_RANK:
                n += 1
        return n

    # ① Surge 模块里的 DOMAIN-SET / RULE-SET 引用
    for mod in sorted((dist_dir / "surge").glob("*.sgmodule")):
        for raw in mod.read_text(encoding="utf-8").splitlines():
            parts = [p.strip() for p in raw.split(",")]
            if len(parts) < 2 or parts[0] not in ("DOMAIN-SET", "RULE-SET"):
                continue
            target = resolve(parts[1])
            if target is None:
                continue
            if not target.exists():
                problems.append(f"{mod.name}: 引用的文件不存在 → {parts[1]}")
                continue
            if count_rules(target, parts[0] == "DOMAIN-SET") == 0:
                problems.append(f"{mod.name}: 引用的规则集为空 → {parts[1]}")

    # ② Mihomo 的 rule-providers
    prov = dist_dir / "mihomo" / "rule-providers.yaml"
    if prov.exists():
        for raw in prov.read_text(encoding="utf-8").splitlines():
            m = re.search(r'url:\s*"([^"]+)"', raw)
            if not m:
                continue
            target = resolve(m.group(1))
            if target is None:
                continue
            if not target.exists():
                problems.append(f"mihomo/rule-providers.yaml: 引用的文件不存在 → {m.group(1)}")
                continue
            if count_rules(target, "/domain/" in m.group(1)) == 0:
                problems.append(f"mihomo/rule-providers.yaml: 引用的规则集为空 → {m.group(1)}")

    # ③ Pipe .pmod 的 ruleSet 引用
    for pmod in sorted((dist_dir / "pipe").glob("*.pmod")):
        for raw in pmod.read_text(encoding="utf-8").splitlines():
            m = re.search(r'url:\s*"([^"]+)"', raw)
            if not m:
                continue
            target = resolve(m.group(1))
            if target is None:
                continue
            if not target.exists():
                problems.append(f"pipe/{pmod.name}: 引用的文件不存在 → {m.group(1)}")
                continue
            if count_rules(target, "/domainset/" in m.group(1)) == 0:
                problems.append(f"pipe/{pmod.name}: 引用的规则集为空 → {m.group(1)}")

    # ④ Reka Rule Pool / Module 的 rule-set 引用
    reka_files = sorted(list((dist_dir / "reka").glob("*.yaml")) + list((dist_dir / "reka").glob("*.rkmod")))
    for yml in reka_files:
        text = yml.read_text(encoding="utf-8")
        defined = set(
            re.findall(r"^  ([A-Za-z0-9][A-Za-z0-9._-]*):\s*$", text, re.M)
        )
        for raw in text.splitlines():
            m = re.match(r"^  - RULE-SET,\s*([^,]+),", raw)
            if not m:
                m = re.match(r"^\s+- match:\s*RULE-SET,\s*(.+?)\s*$", raw)
            if m and m.group(1).strip() not in defined:
                problems.append(
                    f"reka/{yml.name}: 规则引用了未定义的规则集 → {m.group(1).strip()}"
                )
            m = re.search(r"^\s*url:\s*(\S+)\s*$", raw)
            if not m:
                continue
            target = resolve(m.group(1))
            if target is None:
                continue
            if not target.exists():
                problems.append(f"reka/{yml.name}: 引用的文件不存在 → {m.group(1)}")
                continue
            if count_rules(target, "/domainset/" in m.group(1)) == 0:
                problems.append(f"reka/{yml.name}: 引用的规则集为空 → {m.group(1)}")

    if problems:
        raise BuildError("产物自检失败：\n  " + "\n  ".join(problems))


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="rule-hub 构建脚本")
    parser.add_argument("--offline", action="store_true", help="只用本地缓存，不联网")
    parser.add_argument("--check", action="store_true", help="只解析不写盘")
    args = parser.parse_args(argv)

    tz_name = "Asia/Shanghai"
    try:
        cfg_path = SOURCES_DIR / "config.yaml"
        if not cfg_path.exists():
            cfg_path = SOURCES_DIR / "config.json"
        if cfg_path.suffix == ".json":
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        else:
            cfg = load_config(cfg_path)
    except BuildError as exc:
        fail(str(exc))
        return 2

    tz_name = str(cfg.get("timezone") or "Asia/Shanghai")
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    if "OWNER/REPO" in repo or "/" not in repo:
        warn("config.yaml 里的 repo 还是占位符，产物里的链接需要你改成 真实 owner/repo")

    # 参数先校验：避免生成阶段才发现配置写错（此时旧产物已被清理）
    try:
        if int(cfg.get("update_interval", 86400)) <= 0:
            raise ValueError
    except (TypeError, ValueError):
        fail("config.yaml 的 update_interval 必须是正整数")
        return 2

    try:
        selftest()
    except BuildError as exc:
        fail(str(exc))
        return 5

    cat_defs = cfg.get("categories") or []
    if not cat_defs:
        fail("config.yaml 里没有任何分类")
        return 2

    wl, wl_skipped, wl_samples = load_whitelist(SOURCES_DIR / "whitelist.txt")
    log(f"白名单：精确 {len(wl.exact)} 条 / 泛域 {len(wl.suffix)} 条")

    results: List[CategoryResult] = []
    alerts: List[str] = []
    if wl_skipped:
        alerts.append(f"白名单里有 {sum(wl_skipped.values())} 条无法解析，已忽略")
    alerts.extend(wl_samples[:5])

    for cat in cat_defs:
        try:
            res = build_category(cat, cfg, wl, offline=args.offline)
        except BuildError as exc:
            fail(str(exc))
            return 3
        results.append(res)
        log(
            f"[{res.cid}] 原始 {res.raw_total} → 去重 -{res.dup} → 父域吸收 -{res.absorbed} "
            f"→ 白名单 -{res.wl_removed} → 最终 {len(res.rules)}"
        )
        for rule_desc, protected_domain in res.guarded:
            msg = (
                f"[{res.cid}] 受保护域名守卫：上游规则 {rule_desc} 会整体封掉 "
                f"{protected_domain}，已自动剔除"
            )
            warn(msg)
            alerts.append(msg)

    # 跨分类去重（可选）：只在「总是同时加载」的分类之间去重，保证各模块独立可用
    if bool(cfg.get("dedupe_across_categories", False)):
        removed = dedupe_across_categories(results)
        if removed:
            msg = (
                f"跨分类去重：剔除 {removed} 条同组内被前面分类完全覆盖的规则"
                "（whitelist→block、proxy→direct 各自独立，不影响各模块单独使用）"
            )
            log(msg)
            alerts.append(msg)

    # 数量暴跌熔断（仅在联网模式且有历史记录时生效）
    if not args.offline and CACHE_META_PATH.exists():
        try:
            old_counts = json.loads(CACHE_META_PATH.read_text(encoding="utf-8")).get("counts", {})
        except (json.JSONDecodeError, OSError):
            old_counts = {}
        ratio = float(cfg.get("shrink_guard_ratio") or 0.3)
        for res in results:
            for sinfo in res.sources:
                old = old_counts.get(sinfo.url)
                if old and sinfo.unique < max(3, int(old * ratio)):
                    fail(
                        f"[{res.cid}] 上游唯一规则数暴跌：{old} → {sinfo.unique}（阈值 {ratio:.0%}），"
                        f"已中止以防误删规则：{sinfo.url}"
                    )
                    return 4

    state_hash = compute_state_hash(results, cfg)

    prev = read_previous_state()
    if prev.get("hash") == state_hash and prev.get("date"):
        date_str = str(prev["date"])
        log("规则内容与上次完全一致，沿用上次构建时间戳（保证 git diff 为空）")
    else:
        date_str = now_in(tz_name).strftime("%Y-%m-%d %H:%M (%z)")

    if args.check:
        log("--check 模式：解析完成，不写盘")
        return 0

    # ---------- 所有校验（解析、条数暴跌熔断）都通过了，才把这次下载写回缓存
    # 先校验后覆盖：避免上游返回 200 但内容损坏时，把最后一份好缓存顶掉
    for c in results:
        for s in c.sources:
            if s.origin == "network" and s.content:
                cf = cache_file(s.url)
                cf.parent.mkdir(parents=True, exist_ok=True)
                cf.write_text(s.content, encoding="utf-8")

    # ---------- 暂存：先生成到 .dist-staging，校验通过后再整体替换 dist/
    # 中途失败时旧 dist/ 保持原样
    global DIST_DIR, BUILD_STATE_PATH
    final_dist = DIST_DIR
    staging = ROOT / ".dist-staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)
    DIST_DIR = staging
    BUILD_STATE_PATH = staging / ".buildhash"

    # ---------- 清理旧产物（只清 staging，不碰 sources/scripts 和真正的 dist）
    for sub in ("surge", "mihomo", "quanx", "loon", "shadowrocket", "pipe", "reka"):
        target = DIST_DIR / sub
        if target.exists():
            for p in sorted(target.rglob("*"), reverse=True):
                if p.is_file():
                    p.unlink()
    for f in ("LINKS.md", "build-report.md"):
        p = DIST_DIR / f
        if p.exists():
            p.unlink()

    ip_no_resolve = bool(cfg.get("ip_no_resolve", True))
    platform_skips: Dict[str, Dict[str, int]] = {
        "surge": {}, "mihomo": {}, "quanx": {}, "loon": {}, "shadowrocket": {}
    }

    # ---------- 来源声明（每个分类算一次）
    prov: Dict[str, List[str]] = {c.cid: category_provenance(c, cfg, date_str) for c in results}

    # ---------- Surge
    for c in results:
        ds = c.domain_rules
        rs = c.other_rules
        if ds:
            body = [
                f"# rule-hub · {c.name} · DOMAIN-SET（纯域名）",
                "# 由 scripts/build.py 自动生成，请勿手改；要改请改 sources/",
                f"# 条目数：{len(ds)}",
                *prov[c.cid],
                "",
            ]
            body.extend(surge_domain_lines(ds))
            write_text(DIST_DIR / "surge" / "domainset" / f"{c.cid}.list", "\n".join(body) + "\n")
        if rs:
            body = [
                f"# rule-hub · {c.name} · RULE-SET",
                "# 由 scripts/build.py 自动生成，请勿手改；要改请改 sources/",
                f"# 条目数：{len(rs)}",
                *prov[c.cid],
                "",
            ]
            body.extend(surge_rule_lines(rs, ip_no_resolve))
            write_text(DIST_DIR / "surge" / "ruleset" / f"{c.cid}.list", "\n".join(body) + "\n")

    # ---------- 模块
    def pick(kind: str) -> List[CategoryResult]:
        if kind == "all":
            return results
        if kind == "adblock":
            return [c for c in results if c.cid in ("whitelist", "block")]
        return [c for c in results if c.cid not in ("whitelist", "block")]

    for kind, fname in (("all", "all-in-one.sgmodule"), ("adblock", "adblock-only.sgmodule"), ("routing", "routing-only.sgmodule")):
        subset = pick(kind)
        content = build_module(kind, subset, cfg, date_str)
        write_text(DIST_DIR / "surge" / fname, content)

    # ---------- Pipe（.pmod 子模块）
    # Pipe 支持 RULE-SET 的 format: surge / domain-set，但没有 IP-CIDR6，
    # 因此单独生成一份把 IP-CIDR6 换成 IP-CIDR 的规则集。
    for c in results:
        rs = c.other_rules
        if not rs:
            continue
        body = [
            f"# rule-hub · {c.name} · Pipe RULE-SET",
            "# 由 scripts/build.py 自动生成，请勿手改；要改请改 sources/",
            f"# 条目数：{len(rs)}",
            *prov[c.cid],
            "",
        ]
        for line in surge_rule_lines(rs, ip_no_resolve):
            if line.startswith("IP-CIDR6,"):
                line = "IP-CIDR," + line[len("IP-CIDR6,"):]
            body.append(line)
        write_text(DIST_DIR / "pipe" / "ruleset" / f"{c.cid}.list", "\n".join(body) + "\n")

    for kind, fname in (("all", "RuleHub.pmod"), ("adblock", "RuleHub-Adblock.pmod"), ("routing", "RuleHub-Routing.pmod")):
        subset = pick(kind)
        write_text(DIST_DIR / "pipe" / fname, build_pipe_pmod(kind, subset, cfg))

    # ---------- Reka（远程 Rule Pool）
    # 直接引用 dist/surge 的 domainset（domain）和 ruleset（classical），
    # Reka 原生支持 IP-CIDR6，不需要像 Pipe 那样再转一份 ruleset。
    for kind, fname in (("all", "RuleHub.yaml"), ("adblock", "RuleHub-Adblock.yaml"), ("routing", "RuleHub-Routing.yaml")):
        subset = pick(kind)
        write_text(DIST_DIR / "reka" / fname, build_reka_pool(kind, subset, cfg))
    # ---------- Reka（.rkmod 模块）
    # 与规则池同样引用 dist/surge 的规则集；模块带 kind: module，
    # 才能在 Reka 的“预览模块 / 安装并启用”里被识别。
    for kind, fname in (("all", "RuleHub.rkmod"), ("adblock", "RuleHub-Adblock.rkmod"), ("routing", "RuleHub-Routing.rkmod")):
        subset = pick(kind)
        write_text(DIST_DIR / "reka" / fname, build_reka_module(kind, subset, cfg))

    # ---------- Mihomo
    providers: List[str] = []
    for c in results:
        ds = c.domain_rules
        rs = c.other_rules
        if ds:
            body = [
                f"# rule-hub · {c.name} · behavior: domain",
                "# 自动生成，请勿手改",
                *prov[c.cid],
                "payload:",
            ]
            body.extend(mihomo_domain_lines(ds))
            write_text(DIST_DIR / "mihomo" / "domain" / f"{c.cid}.yaml", "\n".join(body) + "\n")
            providers.append(
                f'  rh-{c.cid}:\n'
                f'    type: http\n'
                f'    behavior: domain\n'
                f'    format: yaml\n'
                f'    url: "{resource_url_mihomo(cfg, "domain", c.cid)}"\n'
                f'    path: "./ruleset/rh-{c.cid}.yaml"\n'
                f'    interval: 86400'
            )
        if rs:
            supported = split_supported(
                rs, PLATFORM_SUPPORT["mihomo_classical"], "mihomo", c.cid, platform_skips
            )
            if supported:
                body = [
                    f"# rule-hub · {c.name} · behavior: classical",
                    "# 自动生成，请勿手改",
                    *prov[c.cid],
                    "payload:",
                ]
                body.extend(mihomo_classical_lines(supported, ip_no_resolve))
                write_text(DIST_DIR / "mihomo" / "classical" / f"{c.cid}.yaml", "\n".join(body) + "\n")
                providers.append(
                    f'  rh-{c.cid}-classical:\n'
                    f'    type: http\n'
                    f'    behavior: classical\n'
                    f'    format: yaml\n'
                    f'    url: "{resource_url_mihomo(cfg, "classical", c.cid)}"\n'
                    f'    path: "./ruleset/rh-{c.cid}-classical.yaml"\n'
                    f'    interval: 86400'
                )

    if providers:
        header = [
            "# rule-hub · Mihomo rule-providers 片段",
            "# 用法：把下面内容合并进你的 config.yaml 的 rule-providers: 下",
            "",
            "rule-providers:",
        ]
        write_text(DIST_DIR / "mihomo" / "rule-providers.yaml", "\n".join(header + providers) + "\n")

    # ---------- Quantumult X
    for c in results:
        supported = split_supported(
            c.rules, PLATFORM_SUPPORT["quanx"], "quanx", c.cid, platform_skips
        )
        if not supported:
            continue
        body = [
            f"# rule-hub · {c.name} · Quantumult X filter",
            "# 自动生成，请勿手改",
            "# 注意：QX 不支持 no-resolve，此处已剥离；HOST=DOMAIN, HOST-SUFFIX=DOMAIN-SUFFIX, IP6-CIDR=IP-CIDR6",
            *prov[c.cid],
            "",
        ]
        body.extend(quanx_lines(supported))
        write_text(DIST_DIR / "quanx" / f"{c.cid}.list", "\n".join(body) + "\n")

    # ---------- Loon / Shadowrocket
    for platform in ("loon", "shadowrocket"):
        for c in results:
            supported = split_supported(
                c.rules, PLATFORM_SUPPORT[platform], platform, c.cid, platform_skips
            )
            if not supported:
                continue
            body = [
                f"# rule-hub · {c.name} · {PLATFORM_LABEL[platform]}",
                "# 自动生成，请勿手改",
                *prov[c.cid],
                "",
            ]
            body.extend(surge_rule_lines(supported, ip_no_resolve))
            write_text(DIST_DIR / platform / f"{c.cid}.list", "\n".join(body) + "\n")

    # ---------- LINKS.md
    write_text(DIST_DIR / "LINKS.md", build_links(cfg, results, date_str))

    # ---------- 报告
    write_text(
        DIST_DIR / "build-report.md",
        write_report(results, cfg, date_str, platform_skips, alerts),
    )

    # ---------- 来源与致谢（自动生成）
    write_text(DIST_DIR / "CREDITS.md", build_credits(results, cfg, date_str))

    # ---------- 状态文件
    final_total = sum(len(c.rules) for c in results)
    write_text(
        BUILD_STATE_PATH,
        json.dumps(
            {"hash": state_hash, "date": date_str, "total": final_total},
            ensure_ascii=False,
            indent=2,
        ) + "\n",
    )

    # ---------- 校验通过后，整体替换 dist/
    verify_outputs(DIST_DIR, cfg)
    old_dist = ROOT / ".dist-old"
    if old_dist.exists():
        shutil.rmtree(old_dist)
    if final_dist.exists():
        final_dist.rename(old_dist)
    try:
        staging.rename(final_dist)
    except Exception:
        # 替换阶段失败：把旧目录改回来
        if old_dist.exists() and not final_dist.exists():
            old_dist.rename(final_dist)
        raise
    shutil.rmtree(old_dist, ignore_errors=True)
    DIST_DIR = final_dist
    BUILD_STATE_PATH = final_dist / ".buildhash"

    CACHE_META_PATH.parent.mkdir(parents=True, exist_ok=True)
    counts: Dict[str, int] = {}
    for c in results:
        for s in c.sources:
            if s.origin != "local":
                counts[s.url] = s.unique
    write_text(
        CACHE_META_PATH,
        json.dumps({"counts": counts, "date": date_str}, ensure_ascii=False, indent=2) + "\n",
    )

    total = sum(len(c.rules) for c in results)
    log("")
    log(f"构建完成：{len(results)} 个分类 / {human_size(total)} 条规则 / 时间戳 {date_str}")
    log(f"产物目录：{DIST_DIR}")
    return 0


def resource_url_mihomo(cfg: dict, kind: str, cid: str) -> str:
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    return f"https://raw.githubusercontent.com/{repo}/{branch}/dist/mihomo/{kind}/{cid}.yaml"


def build_links(cfg: dict, results: Sequence[CategoryResult], date_str: str) -> str:
    repo = str(cfg.get("repo") or "OWNER/REPO").strip()
    branch = str(cfg.get("branch") or "main").strip()
    base = f"https://raw.githubusercontent.com/{repo}/{branch}"

    lines: List[str] = [
        "# 订阅直链总表",
        "",
        f"- 生成时间：`{date_str}`",
        f"- 仓库：`{repo}`（分支 `{branch}`）",
        "- 所有链接均为 GitHub Raw 直链，不需要 token",
        "",
        "## Surge 模块（推荐：只订阅这一个）",
        "",
        "| 用途 | 链接 |",
        "|---|---|",
        f"| 全量（分流 + 去广告） | `{base}/dist/surge/all-in-one.sgmodule` |",
        f"| 仅拦截（STUN + 去广告） | `{base}/dist/surge/adblock-only.sgmodule` |",
        f"| 仅分流 | `{base}/dist/surge/routing-only.sgmodule` |",
        "",
        "## Surge 规则集（仅在你不使用模块、要手写引用时才需要）",
        "",
        "| 分类 | DOMAIN-SET | RULE-SET |",
        "|---|---|---|",
    ]
    for c in results:
        ds = f"`{base}/dist/surge/domainset/{c.cid}.list`" if c.domain_rules else "—"
        rs = f"`{base}/dist/surge/ruleset/{c.cid}.list`" if c.other_rules else "—"
        lines.append(f"| {c.name} | {ds} | {rs} |")

    pmods = [
        ("全量（分流 + 去广告）", "RuleHub.pmod"),
        ("仅拦截（STUN + 去广告）", "RuleHub-Adblock.pmod"),
        ("仅分流", "RuleHub-Routing.pmod"),
    ]
    existing = [
        (label, DIST_DIR / "pipe" / name)
        for label, name in pmods
        if (DIST_DIR / "pipe" / name).exists()
    ]
    if existing:
        lines.extend(
            ["", "## Pipe（.pmod 子模块）", "", "| 用途 | 模块链接 | sha256 |", "|---|---|---|"]
        )
        for label, p in existing:
            psha = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f"| {label} | `{base}/dist/pipe/{p.name}` | `{psha}` |")
        full_path = existing[0][1]
        fsha = hashlib.sha256(full_path.read_bytes()).hexdigest()
        lines.extend(
            [
                "",
                "Pipe 的 JSON5 profile 不能单独运行，需要一个顶层 `.pmod` 来使用它。"
                "在顶层模块里（profile 与模块放在同一目录；下面以全量为例，换文件名与 sha 即可用另两个）：",
                "",
                "```js",
                "// @pipe-pmod 1",
                'import profile from "./<你的profile>.json5" with { type: "profile" };',
                f'import ruleHub from "{base}/dist/pipe/{full_path.name}" with {{ type: "pmod", sha256: "{fsha}" }};',
                "",
                "export default {",
                '  meta: { name: "My Pipe" },',
                "  configure(ctx) {",
                "    ctx.use(ruleHub);",
                "    ctx.use(profile);",
                "  },",
                "};",
                "```",
                "",
                "三个子模块互斥，只装一个。默认 `proxy_policy=Proxy`；代理组不叫 Proxy 时在模块设置里改。",
            ]
        )

    reka_pools = [
        ("全量（分流 + 去广告）", "RuleHub.yaml"),
        ("仅拦截（STUN + 去广告）", "RuleHub-Adblock.yaml"),
        ("仅分流", "RuleHub-Routing.yaml"),
    ]
    reka_existing = [
        (label, DIST_DIR / "reka" / name)
        for label, name in reka_pools
        if (DIST_DIR / "reka" / name).exists()
    ]
    if reka_existing:
        lines.extend(
            ["", "## Reka（远程 Rule Pool）", "", "| 用途 | 链接 |", "|---|---|"]
        )
        for label, p in reka_existing:
            lines.append(f"| {label} | `{base}/dist/reka/{p.name}` |")
        lines.extend(
            [
                "",
                "Reka → Profiles → Rule Pool → `+` → Attach Rule Pool → Remote，粘贴对应链接，添加后启用。",
                "规则池不含 MATCH（兜底交给主配置）；`proxy` 是插槽（slot），挂载时自动绑定到代理组，`direct` / `reject` 为内置目标。"
                "规则集从 `dist/surge/domainset/*.list`（domain）和 `dist/surge/ruleset/*.list`（classical）读取，按 `update_interval` 自动更新；"
                "池里只有规则，不含节点。",
                "⚠️ 规则池默认是 `default` 优先级，排在 profile 自己的规则之后（管线：highest → 本配置/拖拽 → default → lowest → MATCH）。"
                "如果 profile 自己已有 `IP-CIDR,100.64.0.0/10,DIRECT` 这类规则，会先命中；要像 Surge 模块一样置顶，请把 Rule Pool 设为 highest 或改用 .rkmod 模块。",
            ]
        )

    reka_modules = [
        ("全量（分流 + 去广告）", "RuleHub.rkmod"),
        ("仅拦截（STUN + 去广告）", "RuleHub-Adblock.rkmod"),
        ("仅分流", "RuleHub-Routing.rkmod"),
    ]
    reka_mod_existing = [
        (label, DIST_DIR / "reka" / name)
        for label, name in reka_modules
        if (DIST_DIR / "reka" / name).exists()
    ]
    if reka_mod_existing:
        lines.extend(
            ["", "## Reka（.rkmod 模块）", "", "| 用途 | 链接 |", "|---|---|"]
        )
        for label, p in reka_mod_existing:
            lines.append(f"| {label} | `{base}/dist/reka/{p.name}` |")
        lines.extend(
            [
                "",
                "Reka → Modules → 添加模块 → 从 URL 安装（先显示“预览模块”，再点“安装并启用”）。"
                "模块必须带 `kind: module`；模块规则会优先于主配置规则。",
                "模块参数可以改四个策略目标：默认 白名单=`direct`、拦截=`reject`、代理=`Proxy`、直连=`direct`；"
                "代理组不叫 `Proxy` 时在模块参数里改。",
                "Rule Pool 与 .rkmod 模块二选一（同一用途别同时启用，否则规则重复）。",
            ]
        )

    lines.extend(["", "## Mihomo / Clash rule-providers", ""])
    lines.append("```yaml")
    lines.append("rule-providers:")
    for c in results:
        if c.domain_rules:
            lines.append(f'  rh-{c.cid}: {{ type: http, behavior: domain, format: yaml, interval: 86400,')
            lines.append(f'    url: "{base}/dist/mihomo/domain/{c.cid}.yaml", path: ./ruleset/rh-{c.cid}.yaml }}')
        if c.other_rules:
            lines.append(f'  rh-{c.cid}-classical: {{ type: http, behavior: classical, format: yaml, interval: 86400,')
            lines.append(f'    url: "{base}/dist/mihomo/classical/{c.cid}.yaml", path: ./ruleset/rh-{c.cid}-classical.yaml }}')
    lines.append("```")

    lines.extend(["", "## Quantumult X", "", "| 分类 | 链接 |", "|---|---|"])
    for c in results:
        if c.rules:
            lines.append(f"| {c.name} | `{base}/dist/quanx/{c.cid}.list` |")

    lines.extend(["", "## Loon", "", "| 分类 | 链接 |", "|---|---|"])
    for c in results:
        if c.rules:
            lines.append(f"| {c.name} | `{base}/dist/loon/{c.cid}.list` |")

    lines.extend(["", "## Shadowrocket", "", "| 分类 | 链接 |", "|---|---|"])
    for c in results:
        if c.rules:
            lines.append(f"| {c.name} | `{base}/dist/shadowrocket/{c.cid}.list` |")

    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        fail(str(exc))
        sys.exit(2)
