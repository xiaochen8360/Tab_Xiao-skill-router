#!/usr/bin/env python3
"""Rank skills for a user request and emit an explainable route plan."""
from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path


STOPWORDS = {
    "the", "and", "for", "with", "this", "that", "from", "into", "what", "which",
    "我的", "这个", "那个", "一下", "帮我", "需要", "可以", "怎么", "什么", "看看",
}

CN_TERMS = [
    "小红书", "公众号", "启动项", "清理空间", "磁盘", "存储", "重启", "开机", "视频", "剪辑",
    "字幕", "转录", "拉片", "文章", "写作", "发布", "微博", "微信", "飞书", "知识库",
    "技能", "skill", "路由", "调度", "进化", "创建", "项目", "代码", "前端", "测试",
    "图片", "封面", "图卡", "配图", "正文配图", "小黑", "小黑实物场景图", "小黑 2.0",
    "实物图", "真实物件", "打工人共鸣图", "彩蛋模式", "长卷故事图", "超横版",
    "翻译", "网页", "调研", "研究",
]

BUNDLE_RULES = [
    {
        "name": "xiaohei_object_scene",
        "keywords": ["小黑", "小黑实物场景图", "小黑 2.0", "实物图", "真实物件", "打工人共鸣图", "正文配图", "彩蛋模式", "长卷故事图", "超横版"],
        "skills": ["ian-xiaohei-scenes"],
        "stages": ["提炼文章处境", "选择标准/彩蛋模式", "锁定母版", "生成 shot list 或提示词", "QA 检查"],
    },
    {
        "name": "video_to_social",
        "keywords": ["视频", "剪辑", "字幕", "小红书", "短视频", "拉片", "transcript", "video"],
        "skills": ["transcript-skill", "shot-study-skill", "baoyu-image-cards", "xiaohongshu-publisher"],
        "stages": ["提取素材", "分析结构", "生成图文资产", "准备发布草稿"],
    },
    {
        "name": "article_to_wechat",
        "keywords": ["文章", "公众号", "微信", "markdown", "md", "排版", "发布"],
        "skills": ["khazix-writer", "baoyu-format-markdown", "md2wechat", "baoyu-post-to-wechat"],
        "stages": ["理解素材", "写作/改稿", "排版转换", "发布前确认"],
    },
    {
        "name": "repo_improvement",
        "keywords": ["项目", "repo", "代码", "审查", "开发", "前端", "测试", "预览"],
        "skills": ["health-check-repo", "project-audit", "frontend-design", "webapp-testing"],
        "stages": ["检查项目", "定位问题", "实现修改", "验证结果"],
    },
    {
        "name": "skill_maintenance",
        "keywords": ["skill", "技能", "路由", "调度", "进化", "创建"],
        "skills": ["tab-xiao-skill-router", "skill-creator", "neat-freak"],
        "stages": ["扫描技能库", "生成路由/维护建议", "人工确认后修改", "记录结果"],
    },
    {
        "name": "mac_cleanup",
        "keywords": ["mac", "磁盘", "存储", "启动项", "清理", "空间", "开机"],
        "skills": ["storage-analyzer", "neat-freak"],
        "stages": ["只读扫描", "分级建议", "确认后执行", "复查"],
    },
]


def tokenize(text: str) -> list[str]:
    text = text.lower()
    words = re.findall(r"[a-zA-Z0-9_.+-]+", text)
    words.extend(term for term in CN_TERMS if term.lower() in text)
    # Keep short CJK fallback phrases only when no known term is found.
    if not any(term.lower() in text for term in CN_TERMS):
        words.extend(re.findall(r"[\u4e00-\u9fff]{2,4}", text))
    result = []
    for w in words:
        if w not in STOPWORDS and len(w) > 1 and w not in result:
            result.append(w)
    return result


def load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def score_skill(skill: dict, query_terms: list[str]) -> tuple[float, list[str]]:
    hay_name = f"{skill.get('name','')} {skill.get('folder','')}".lower()
    hay_desc = skill.get("description", "").lower()
    cats = " ".join(skill.get("categories", [])).lower()
    reasons = []
    score = 0.0
    for term in query_terms:
        t = term.lower()
        if t in hay_name:
            score += 5
            reasons.append(f"name:{term}")
        if t in hay_desc:
            score += 2
            reasons.append(f"description:{term}")
        if t in cats:
            score += 1.5
            reasons.append(f"category:{term}")
    if skill.get("deprecated"):
        score *= 0.65
        reasons.append("deprecated")
    if skill.get("has_scripts") and score > 0:
        score += 0.25
    return score, sorted(set(reasons))[:8]


def bundle_match(request: str) -> list[dict]:
    hay = request.lower()
    matches = []
    for rule in BUNDLE_RULES:
        hits = [k for k in rule["keywords"] if k.lower() in hay]
        if hits:
            matches.append({"bundle": rule["name"], "hits": hits, "skills": rule["skills"], "stages": rule["stages"]})
    for match in matches:
        if match["bundle"] == "xiaohei_object_scene" and len(match.get("hits", [])) >= 2:
            return [match]
    return matches


def build_plan(request: str, registry: dict, limit: int) -> dict:
    terms = tokenize(request)
    scored = []
    for skill in registry.get("skills", []):
        score, reasons = score_skill(skill, terms)
        if score > 0:
            scored.append({"score": round(score, 3), "name": skill["name"], "folder": skill["folder"], "categories": skill["categories"], "reasons": reasons})
    scored.sort(key=lambda x: x["score"], reverse=True)
    bundles = bundle_match(request)
    selected = []
    seen = set()
    for b in bundles:
        for name in b["skills"]:
            for skill in registry.get("skills", []):
                if name in (skill.get("name"), skill.get("folder")) and skill["name"] not in seen:
                    selected.append({"name": skill["name"], "folder": skill["folder"], "why": f"bundle:{b['bundle']}"})
                    seen.add(skill["name"])
    supplemental_threshold = 5.0 if bundles else 0.01
    for item in scored[:limit]:
        if item["score"] < supplemental_threshold:
            continue
        if item["name"] not in seen:
            selected.append({"name": item["name"], "folder": item["folder"], "why": ", ".join(item["reasons"]) or "keyword match"})
            seen.add(item["name"])
        if len(selected) >= limit:
            break
    stages = infer_bundle_stages(bundles) if bundles else infer_stages(selected)
    risk = infer_risk(request)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "request": request,
        "query_terms": terms,
        "selected": selected,
        "stages": stages,
        "candidate_scores": scored[: max(limit * 2, 8)],
        "bundles": bundles,
        "risk": risk,
    }


def infer_stages(selected: list[dict]) -> list[str]:
    if not selected:
        return ["澄清需求", "普通处理", "总结结果"]
    return ["理解需求", "加载选中技能", "分阶段执行", "验证并记录"]


def infer_bundle_stages(bundles: list[dict]) -> list[str]:
    if not bundles:
        return ["理解需求", "加载选中技能", "分阶段执行", "验证并记录"]
    # Prefer the bundle with the most keyword hits, not simply the first rule.
    best = sorted(bundles, key=lambda b: len(b.get("hits", [])), reverse=True)[0]
    return best["stages"]


def infer_risk(request: str) -> list[str]:
    risk_words = ["删除", "清理", "发布", "发送", "付款", "购买", "sudo", "rm ", "移到废纸篓", "push", "commit"]
    hits = [w for w in risk_words if w.lower() in request.lower()]
    if hits:
        return [f"需要用户确认后再执行高风险动作: {', '.join(hits)}"]
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("request")
    ap.add_argument("--registry", default=str(Path(__file__).resolve().parents[1] / "registry" / "skills_registry.json"))
    ap.add_argument("--limit", type=int, default=6)
    args = ap.parse_args()
    plan = build_plan(args.request, load_registry(Path(args.registry)), args.limit)
    print(json.dumps(plan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
