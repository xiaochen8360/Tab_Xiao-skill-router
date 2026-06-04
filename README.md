# Tab_Xiao Skill Router

[中文说明](./README.zh-CN.md)

![Tab_Xiao Skill Router desk scene](./assets/images/router-desk.svg)

Tab_Xiao Skill Router is a Codex skill that sits above a local skill library. It helps the agent translate a fuzzy user request into the right skill, workflow bundle, and execution plan.

It is built for the moment when your machine has dozens or hundreds of skills and the user should no longer need to remember names like `storage-analyzer`, `khazix-writer`, `xiaohongshu-publisher`, or `ian-xiaohei-scenes`.

If this saves you from hunting through a pile of skill names, please leave a Star. It helps other skill-heavy agents find this little routing desk.

## What It Does

- Scans installed Codex skills into a local registry.
- Ranks skills for a user request with explainable keyword and category signals.
- Detects workflow bundles such as video-to-social, article-to-WeChat, Mac cleanup, repo improvement, and Xiaohei object-scene illustration.
- Shows which skills will be used, why they were selected, and what stages will run.
- Keeps generated registry and usage logs local, so public repositories do not leak personal paths or workflow history.

## Visual Workflow

![Tab_Xiao Skill Router workflow line](./assets/images/router-long-scroll.svg)

The README visuals use the `ian-xiaohei-scenes` style: a small black character, real objects, physical actions, short labels, and generous white space. The router itself works the same way: it turns abstract intent into visible actions.

## Repository Layout

```text
.
├── SKILL.md
├── scripts/
│   ├── scan_skills.py
│   └── route_request.py
├── references/
│   └── categories.md
├── registry/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
└── assets/
    └── images/
```

`registry/*.json` and `logs/*.jsonl` are ignored on purpose. They are local runtime artifacts.

## Install

Clone this repository into your Codex skills directory:

```bash
git clone https://github.com/xiaochen8360/Tab_Xiao-skill-router.git \
  ~/.agents/skills/Tab_Xiao-skill-router
```

If your Codex setup uses `~/.codex/skills`, install there instead:

```bash
git clone https://github.com/xiaochen8360/Tab_Xiao-skill-router.git \
  ~/.codex/skills/Tab_Xiao-skill-router
```

Restart Codex after installation.

## Build The Local Registry

```bash
python3 scripts/scan_skills.py \
  --skills-dir ~/.agents/skills \
  --out registry/skills_registry.json
```

## Route A Request

```bash
python3 scripts/route_request.py \
  "Help me turn this video into a Xiaohongshu post" \
  --registry registry/skills_registry.json
```

Example output:

```json
{
  "selected": [
    {"name": "transcript-skill", "why": "bundle:video_to_social"},
    {"name": "shot-study-skill", "why": "bundle:video_to_social"},
    {"name": "baoyu-image-cards", "why": "bundle:video_to_social"},
    {"name": "xiaohongshu-publisher", "why": "bundle:video_to_social"}
  ],
  "stages": ["提取素材", "分析结构", "生成图文资产", "准备发布草稿"]
}
```

## Built-In Bundles

- `video_to_social`: transcription, shot study, image cards, Xiaohongshu publishing.
- `article_to_wechat`: long-form writing, formatting, WeChat HTML, WeChat publishing.
- `repo_improvement`: repo health, audit, frontend work, webapp testing.
- `skill_maintenance`: router, skill creation, cleanup notes.
- `mac_cleanup`: storage analysis, confirmation gate, post-check.
- `xiaohei_object_scene`: `ian-xiaohei-scenes` for Xiaohei real-object illustrations and long-scroll story images.

## Safety Policy

The router is suggestion-first.

It should not automatically delete files, publish posts, send messages, spend money, change credentials, or rewrite other skills without user confirmation. High-risk actions should be surfaced in the plan before execution.

## License

MIT
