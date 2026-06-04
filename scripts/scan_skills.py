#!/usr/bin/env python3
"""Scan local Codex skills and build a compact registry."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


CATEGORY_KEYWORDS = {
    "content": ["write", "writing", "article", "markdown", "wechat", "translate", "文案", "文章", "写作", "翻译", "公众号"],
    "visual": ["image", "cover", "comic", "diagram", "infographic", "design", "illustration", "图片", "配图", "封面", "漫画", "图卡", "图表"],
    "video": ["video", "transcript", "remotion", "shot", "clip", "字幕", "转录", "视频", "剪辑", "拉片"],
    "publishing": ["post", "publish", "wechat", "weibo", "xiaohongshu", "twitter", "x ", "发布", "草稿", "小红书", "微博"],
    "obsidian": ["obsidian", "vault", "wikilink", "knowledge base", "note", "笔记", "知识库"],
    "lark": ["lark", "feishu", "飞书", "calendar", "sheet", "doc", "base", "im"],
    "dev": ["repo", "code", "frontend", "github", "test", "mcp", "harness", "project", "开发", "项目", "代码"],
    "research": ["research", "deep", "url", "web", "pdf", "news", "ai hot", "调研", "研究", "网页", "资讯"],
    "system": ["storage", "disk", "mac", "windows", "startup", "cleanup", "runtime", "存储", "磁盘", "清理", "启动"],
    "router": ["skill", "router", "orchestrator", "creator", "技能", "调度", "路由"],
}

DEPRECATED_RE = re.compile(r"\[deprecated|^deprecated|deprecated:", re.I)


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    raw = text[3:end].strip().splitlines()
    data = {}
    current = None
    for line in raw:
        if not line.strip():
            continue
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            key, value = line.split(":", 1)
            current = key.strip()
            data[current] = value.strip().strip("\"'")
        elif current and (line.startswith(" ") or line.startswith("\t")):
            data[current] = (data.get(current, "") + " " + line.strip()).strip()
    return data


def categorize(name: str, description: str) -> list[str]:
    hay = f"{name} {description}".lower()
    cats = []
    for cat, words in CATEGORY_KEYWORDS.items():
        if any(w.lower() in hay for w in words):
            cats.append(cat)
    return cats or ["other"]


def scan(skills_dir: Path) -> list[dict]:
    entries = []
    for item in sorted(skills_dir.iterdir(), key=lambda p: p.name.lower()):
        if item.name.startswith(".") or item.name == "codex-primary-runtime":
            continue
        skill_md = item / "SKILL.md"
        if not skill_md.exists():
            continue
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        name = fm.get("name") or item.name
        description = fm.get("description") or ""
        deprecated = bool(DEPRECATED_RE.search(description))
        entries.append(
            {
                "folder": item.name,
                "name": name,
                "path": str(item),
                "description": description,
                "categories": categorize(name, description),
                "deprecated": deprecated,
                "has_scripts": (item / "scripts").exists(),
                "has_references": (item / "references").exists(),
                "mtime": datetime.fromtimestamp(skill_md.stat().st_mtime, timezone.utc).isoformat(),
            }
        )
    return entries


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills-dir", default="/Users/deermind/.agents/skills")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    skills_dir = Path(args.skills_dir).expanduser()
    entries = scan(skills_dir)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "skills_dir": str(skills_dir),
        "count": len(entries),
        "skills": entries,
    }
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {out} ({len(entries)} skills)")
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
