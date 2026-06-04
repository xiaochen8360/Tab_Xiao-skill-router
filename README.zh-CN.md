# Tab_Xiao Skill Router

[English README](./README.md)

![Tab_Xiao Skill Router 桌面小现场](./assets/images/router-desk.svg)

`Tab_Xiao Skill Router` 是一个放在本地 skill 库上层的 Codex 调度型 skill。它解决的问题很朴素：当你的机器里已经有几十个、上百个 skill 时，用户不应该再记 skill 名，用户只需要说需求。

它负责把一句模糊需求翻译成：

```text
合适的 skill 组合 + 执行阶段 + 风险确认 + 可视化说明
```

如果这个小工具帮你少翻一次技能列表，也请看官们顺手留下一个 Star。它会让更多有一堆 skill 却记不住名字的人找到这个小路由台。

## 它做什么

- 扫描本机已安装的 Codex skills，生成本地 registry。
- 根据用户需求对 skill 做可解释排序。
- 识别常见 workflow bundle，例如视频转小红书、文章转公众号、Mac 清理、项目审查、小黑实物场景图。
- 在执行前展示“启用了哪些 skill、为什么启用、每一步做什么”。
- registry 和 usage log 默认只保留本地，不上传公开仓库，避免泄漏本机路径和使用记录。

## 图文工作流

![Tab_Xiao Skill Router 长卷工作流](./assets/images/router-long-scroll.svg)

这两张 README 图使用 `ian-xiaohei-scenes` 的图文方式：小黑、真实物件、物理动作、短标签和大量留白。Router 的工作也类似：把抽象意图变成一组看得见的动作。

## 目录结构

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

`registry/*.json` 和 `logs/*.jsonl` 会被 `.gitignore` 忽略。它们是本地运行时产物，不适合公开上传。

## 安装

克隆到你的 Codex skills 目录：

```bash
git clone https://github.com/xiaochen8360/Tab_Xiao-skill-router.git \
  ~/.agents/skills/Tab_Xiao-skill-router
```

如果你的环境使用 `~/.codex/skills`：

```bash
git clone https://github.com/xiaochen8360/Tab_Xiao-skill-router.git \
  ~/.codex/skills/Tab_Xiao-skill-router
```

安装后重启 Codex。

## 生成本地索引

```bash
python3 scripts/scan_skills.py \
  --skills-dir ~/.agents/skills \
  --out registry/skills_registry.json
```

## 路由一个需求

```bash
python3 scripts/route_request.py \
  "帮我把这个视频整理成小红书内容" \
  --registry registry/skills_registry.json
```

示例输出：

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

## 内置 Bundle

- `video_to_social`：视频转录、拉片分析、图卡生成、小红书草稿。
- `article_to_wechat`：长文写作、Markdown 排版、公众号 HTML、公众号发布。
- `repo_improvement`：项目健康检查、项目审查、前端修改、本地测试。
- `skill_maintenance`：技能路由、技能创建、技能清理建议。
- `mac_cleanup`：存储分析、确认后清理、复查。
- `xiaohei_object_scene`：调用 `ian-xiaohei-scenes` 做小黑实物场景图和彩蛋长卷故事图。

## 安全策略

Router 是“建议优先”，不是“自动乱动”。

它不应该在未确认时自动删除文件、发布内容、发送消息、花钱、改凭证，或自动重写其他 skill。凡是高风险动作，都应该先展示计划并等待用户确认。

## License

MIT
