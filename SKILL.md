---
name: tab-xiao-skill-router
description: "Tab_Xiao-skill-router: route user requests to the right local Codex skills and workflow bundles. Use when the user asks \"用哪个 skill\", \"安排合适的 skill\", \"自动选择技能\", \"技能调度\", \"skill router\", \"skill orchestrator\", \"帮我处理这个需求但我不知道该用哪个技能\", or when a task is complex enough to benefit from multiple skills, subagents, staged execution, visual execution plans, skill usage tracking, or skill-library cleanup recommendations. Also use when the user wants to inspect, categorize, maintain, prune, merge, or evolve the local skill library without remembering skill names."
---

# Tab_Xiao Skill Router

Act as the dispatch layer above the user's local skills. Do not solve a broad request by guessing from memory first; inspect the registry and propose a compact skill plan.

## Core Workflow

1. **Refresh registry when stale or missing.**
   - Run `python3 scripts/scan_skills.py --skills-dir /Users/deermind/.agents/skills --out registry/skills_registry.json`.
   - Use the registry as the source of truth for installed skills.
2. **Route the request.**
   - Run `python3 scripts/route_request.py "<user request>" --registry registry/skills_registry.json`.
   - Read the JSON output and adjust with judgment when the script misses context.
3. **Show the visual plan before substantial work.**
   - Include selected skills, why they were selected, execution stages, and any excluded high-scoring skills.
   - For destructive, publishing, spending, credential, or externally visible actions, stop and get user confirmation before execution.
4. **Execute with progressive disclosure.**
   - Load only the selected skill bodies that are needed for the current stage.
   - If multiple skills apply, sequence them explicitly. Use subagents when the environment has a subagent tool and the work can run independently.
5. **Record usage after execution.**
   - Append one JSONL event to `logs/usage.jsonl` with request summary, selected skills, stages, result, failures, and cleanup recommendations.

## Output Shape

For planning or before execution, use this compact format:

```text
需求理解：
- ...

本次启用：
1. skill-name - reason
2. skill-name - reason

执行流：
[stage] -> [stage] -> [stage]

风险/确认：
- ...
```

For quick requests, keep the plan to 3-6 lines and proceed. For high-risk actions, make the confirmation gate explicit.

## Routing Policy

- Prefer existing specialized skills over generic reasoning.
- Prefer small skill combinations over loading many skills.
- Prefer user's local workflow skills when they match the task, especially Obsidian, media, publishing, repository, and Tab_Xiao branded workflows.
- Treat deprecated skills as aliases and route to their replacement when the description says so.
- Never auto-delete, auto-publish, auto-send, or auto-modify other skills without user confirmation.
- Skill evolution is suggestion-first: observe failures, propose patches, then wait for approval.

## Bundled Resources

- `scripts/scan_skills.py`: scans installed skills and writes `registry/skills_registry.json`.
- `scripts/route_request.py`: ranks skills and emits a JSON execution plan.
- `references/categories.md`: category taxonomy and common workflow bundles.
- `registry/skills_registry.json`: generated local index. Refresh it after installing, deleting, or editing skills.
- `logs/usage.jsonl`: append-only local usage telemetry.
