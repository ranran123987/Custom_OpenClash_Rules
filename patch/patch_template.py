#!/usr/bin/env python3
"""Replayable patch layer for Aethersailor Custom_Clash.ini.
Usage: patch_template.py <ini> [ruleset_base_url]
Default ruleset base points at ranran123987 fork via jsdelivr.
"""
import re, sys
path = sys.argv[1]
base = sys.argv[2] if len(sys.argv) > 2 else "https://cdn.jsdelivr.net/gh/ranran123987/Custom_OpenClash_Rules@main"
COUNTRIES = ["🇭🇰 香港节点","🇺🇸 美国节点","🇯🇵 日本节点","🇸🇬 新加坡节点","🇼🇸 台湾节点","🇰🇷 韩国节点","🇦🇺 澳大利亚节点"]
HOMES = ["🏠 回家-N100","🏠 回家-ThinkPad"]
lines = open(path, encoding="utf-8").read().splitlines()
out, schwab_done = [], False
for line in lines:
    if "cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main" in line:
        line = line.replace("https://cdn.jsdelivr.net/gh/Aethersailor/Custom_OpenClash_Rules@main", base)
    if line.startswith("ruleset=") and not schwab_done and "category-communication" in line:
        out.append("ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,schwab.com")
        out.append("ruleset=🚀 手动选择,[]DOMAIN-SUFFIX,schwabcdn.com")
        schwab_done = True
    if line.startswith("custom_proxy_group="):
        body = line[len("custom_proxy_group="):]
        parts = body.split("`")
        name, gtype = parts[0], parts[1]
        if "自动选择" in name:
            continue
        refs = [p[2:] for p in parts[2:] if p.startswith("[]")]
        regex = [p for p in parts[2:] if not p.startswith("[]") and not p.startswith("http") and p != ".*" and not re.fullmatch(r"[\d,]+", p)]
        if name in COUNTRIES[:6]:  # country url-test -> select
            out.append(f"custom_proxy_group={name}`select`" + "`".join(regex))
            continue
        if "全球直连" in name:
            out.append(line); continue
        if "手动选择" in name:
            members = [f"[]{c}" for c in COUNTRIES] + [f"[]{h}" for h in HOMES] + [".*"]
        else:  # every business group: full options
            members = ["[]🚀 手动选择"] + [f"[]{h}" for h in HOMES] + [f"[]{c}" for c in COUNTRIES]
            if "🎯 全球直连" in refs: members.append("[]🎯 全球直连")
            if "🐟 漏网之鱼" in refs: members.append("[]🐟 漏网之鱼")
            members.append(".*")
        out.append(f"custom_proxy_group={name}`select`" + "`".join(members))
        continue
    out.append(line)
# insert Australia group before 全球直连 group
idx = next(i for i,l in enumerate(out) if l.startswith("custom_proxy_group=🎯"))
out.insert(idx, "custom_proxy_group=🇦🇺 澳大利亚节点`select`(悉尼|Sydney|Australia)")
text = "\n".join(out) + "\n"
assert "url-test" not in text, "url-test remains"
assert "自动选择" not in text, "auto group remains"
assert schwab_done and "schwab.com" in text
assert "🇦🇺 澳大利亚节点" in text
assert text.count("custom_proxy_group=") >= 35
open(path, "w", encoding="utf-8").write(text)
print("patched ok, groups:", text.count("custom_proxy_group="))
