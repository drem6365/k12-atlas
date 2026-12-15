#!/usr/bin/env python3
"""从 9 份活页课本 HTML 的解析结果（/tmp/live_parse.json，由 /tmp/parse_live.js 生成）
输出可读素材库 活页素材库.md 与结构化 活页素材库.json。"""
import json, re, html, os

SRC = "/tmp/live_parse.json"
OUT_MD = "活页素材库.md"
OUT_JSON = "活页素材库.json"

def clean(t):
    t = re.sub(r"<br\s*/?>", "\n", t or "")
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t).strip()

d = json.load(open(SRC, encoding="utf-8"))

rows = []
for b, v in d.items():
    L = v["lessons"]
    rows.append((
        b, len(L),
        sum(1 for x in L if len(x["steps"]) >= 3),
        sum(len(x["steps"]) for x in L),
        sum(1 for x in L if x.get("prompts")),
        sum(1 for x in L if x.get("predict")),
        sum(1 for x in L if x["quizzes"]),
        sum(len(x["inst"]) for x in L),
    ))

out = ["# 活页课本素材库\n",
       "从 9 份 `活页课本-*.html` 的场景注册表里逐张抽出：探究问题（含选项与答案）、学生要做、"
       "分步文案、操作与观察提示、器材、课本原话、结论解释、关系式、课本出处。\n",
       "## 总览\n",
       "| 册 | 有交互场景 | 其中≥3步 | 分步总数 | 有操作提示 | 有探究问题 | 有想一想 | 器材条目 |",
       "|---|---|---|---|---|---|---|---|"]
tot = [0] * 7
for r in sorted(rows, key=lambda x: -x[1]):
    out.append("| " + " | ".join(str(x) for x in r) + " |")
    for i in range(7):
        tot[i] += r[i + 1]
out.append("| **合计** | " + " | ".join(f"**{x}**" for x in tot) + " |")
out.append("\n对照书里的 303 张活页：**219 张带 3D 场景**，其余 84 张"
           "（化学 19、物理 62、地理 2、英语 1）只有书页图、没有交互场景。\n")

for b, v in sorted(d.items(), key=lambda r: -len(r[1]["lessons"])):
    out.append(f"\n---\n\n## {b}（{len(v['lessons'])} 张）\n")
    for x in v["lessons"]:
        out.append(f"### {x['fig']} {x['title']} · `{x['k']}`\n")
        meta = " · ".join([p for p in [
            x["page"], x["stamp"],
            (f"{len(x['steps'])} 步" if x["steps"] else "无分步"),
            (f"{len(x['inst'])} 件器材" if x["inst"] else ""),
        ] if p])
        out.append(f"*{meta}*\n")
        p = x.get("predict")
        if p:
            out.append("**探究问题**：" + clean(p["q"]) + "\n")
            out.append("选项：" + " ｜ ".join(("✔ " if i == p["answer"] else "　") + clean(o)
                                            for i, o in enumerate(p["options"])) + "\n")
            if p.get("hint"):
                out.append(f'> {clean(p["hint"])}\n')
        if clean(x.get("need") or ""):
            out.append("**学生要做**：" + clean(x["need"]) + "\n")
        if x["steps"]:
            out.append("**分步**：")
            out += [f"{i}. {clean(t)}" for i, t in enumerate(x["steps"], 1)]
            out.append("")
        elif x.get("prompts"):
            out.append("**操作与观察提示**：")
            out += ["- " + clean(t) for t in x["prompts"]]
            out.append("")
        if x["inst"]:
            out.append("**器材**：" + "、".join(x["inst"]) + "\n")
        c = x.get("conclusion") or {}
        if clean(c.get("quote") or ""):
            out.append("**课本原话**：" + clean(c["quote"]) + "\n")
        if clean(c.get("formula") or ""):
            out.append("**关系式**：" + clean(c["formula"]) + "\n")
        if clean(c.get("why") or ""):
            out.append("**为什么**：" + clean(c["why"]) + "\n")
        if x["quizzes"]:
            out.append("**想一想**：")
            for q in x["quizzes"]:
                out.append(f'- {clean(q["q"])} → ' + " ｜ ".join(
                    ("✔ " if i == q["answer"] else "") + clean(o) for i, o in enumerate(q["options"])))
            out.append("")
        if clean(c.get("src") or ""):
            out.append(f'<sub>{clean(c["src"])}</sub>\n')

open(OUT_MD, "w", encoding="utf-8").write("\n".join(out))

def cl(L):
    R = dict(L)
    R["need"] = clean(L.get("need") or "")
    R["steps"] = [clean(t) for t in L["steps"]]
    R["prompts"] = [clean(t) for t in (L.get("prompts") or [])]
    R.pop("labels", None)
    R["conclusion"] = {k: clean((L.get("conclusion") or {}).get(k) or "")
                       for k in ("quote", "formula", "why", "src")}
    if L.get("predict"):
        R["predict"] = {"q": clean(L["predict"]["q"]),
                        "hint": clean(L["predict"].get("hint") or ""),
                        "options": [clean(o) for o in L["predict"]["options"]],
                        "answer": L["predict"]["answer"]}
    R["quizzes"] = [{"q": clean(q["q"]), "options": [clean(o) for o in q["options"]],
                     "answer": q["answer"]} for q in L["quizzes"]]
    return R

js = {b: {"file": v["file"], "lessons": [cl(x) for x in v["lessons"]]} for b, v in d.items()}
json.dump(js, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("md", os.path.getsize(OUT_MD), "json", os.path.getsize(OUT_JSON), tot)
