# 知识地图数据规范

生成或更新交互式 HTML 前读取本文件。完整可运行示例见 [example-map.json](example-map.json)。

## 顶层字段

```json
{
  "title": "地图标题",
  "subtitle": "一句话概览",
  "learner": {},
  "scope": {},
  "nodes": [],
  "edges": [],
  "stages": [],
  "confusions": [],
  "misconceptions": [],
  "self_check": [],
  "next_nodes": []
}
```

`title`、`nodes`、`edges`、`stages` 必填，其余可省略但建议补齐。JSON 使用 UTF-8，不包含注释。

## learner 与 scope

```json
"learner": {
  "goal": "能独立完成一个可验证成果",
  "level": "完全没接触",
  "time_budget": "每周 5 小时，共 8 周",
  "orientation": "应用导向",
  "assumptions": ["当前基础为假设"]
},
"scope": {
  "included": ["本次覆盖内容"],
  "excluded": ["暂不纳入的内容"],
  "outcome": "学成后的可验证能力"
}
```

## 节点 nodes

| 字段 | 必填 | 可选值或要求 |
|---|---|---|
| `id` | 是 | 稳定且唯一的字符串，如 `N01`；更新时不重用旧编号 |
| `label` | 是 | 简短节点名 |
| `level` | 是 | `1`、`2`、`3`、`4`，对应 L1～L4 |
| `type` | 是 | `concept`、`principle`、`method`、`tool`、`practice`、`milestone` |
| `importance` | 是 | `required`、`recommended`、`optional` |
| `difficulty` | 是 | `beginner`、`intermediate`、`advanced` |
| `status` | 否 | `not_started`、`learning`、`mastered`、`confused`、`deep_dive`、`skipped`；默认 `not_started` |
| `order` | 否 | 建议学习顺序，正整数 |
| `summary` | 是 | 30 字以内的直白解释 |
| `mastery` | 是 | 以“能……”描述的可验证标准 |
| `stage_id` | 否 | 对应 `stages[].id` |
| `practice` | 否 | 与该节点连接的练习或操作 |
| `example` | 否 | 直观类比、例子或易混点说明 |
| `content` | 否 | 学习卡对象；结构见下节。省略时保持旧版节点详情，不伪造学习内容 |

## 学习卡 content

学习卡让节点从“知道要学什么”变成“可以直接学习、练习和自测”。完整学习卡必须包含直白解释、学习价值、类比、关键点、易错点、实际应用、练习和自测；没有适用公式时 `formulas` 使用空数组。

```json
"content": {
  "source_mode": "source_based",
  "basis": "主要内容依据上传讲义；AI 补充单独标注",
  "plain_explanation": "用直白语言解释它是什么",
  "why_it_matters": "它解决什么问题",
  "analogy": "帮助理解的类比或直观例子",
  "key_points": ["正式知识点一", "正式知识点二"],
  "formulas": [
    {"expression": "公式或表达式（纯文本，供无网络时降级显示）", "latex": "H(f_X,f_Y)=\\exp\\left[jkz\\sqrt{1-\\lambda^{2}(f_X^{2}+f_Y^{2})}\\right]", "meaning": "变量含义", "conditions": "适用条件"}
  ],
  "common_mistakes": ["易混点或常见错误"],
  "project_connection": "与用户项目或实际任务的联系",
  "ai_supplement": ["资料之外的补充解释、类比或提示"],
  "practice": [
    {"task": "可执行的练习", "completion": "可观察的完成标准"}
  ],
  "self_test": [
    {"question": "自测问题", "answer": "参考答案或判断依据"}
  ],
  "sources": [
    {"title": "上传资料名称", "locator": "章节、页码、段落或全文"}
  ],
  "resources": [
    {"title": "延伸资料", "locator": "具体章节或位置", "url": "https://example.com", "note": "学习用途"}
  ]
}
```

### 来源约束

- **未上传资料**：由 AI 按节点目标、用户基础和项目场景自动生成，`source_mode` 设为 `ai_generated`。学习卡明确提示关键事实、公式与结论需要核验；不得编造教材、论文、页码或链接。
- **已上传资料**：`source_mode` 设为 `source_based`。`plain_explanation`、`why_it_matters`、`analogy`、`key_points`、`formulas`、`common_mistakes`、`project_connection` 必须忠实于资料，不得改变资料中的事实、公式、条件或结论。
- 资料之外的 AI 补充只能写入 `ai_supplement`，网页会标为“AI 补充 · 不属于资料原文”。资料未覆盖的内容不得伪装成资料原文；资料之间存在冲突时，在 `basis` 中说明冲突，不擅自统一口径。
- 练习和自测可由 AI 依据资料设计，但题目、答案与完成标准不得引入资料无法支持的结论。`sources` 必须列出实际使用的资料名称和具体位置；无法定位到章节或页码时填“全文”，不要虚构位置。
- `resources` 只用于进一步学习，不等于本卡的内容依据。外部链接必须真实可核验，网页仅打开 `http` 和 `https` 地址。

### 字段要求

| 字段 | 要求 |
|---|---|
| `source_mode` | 必填，`ai_generated` 或 `source_based` |
| `basis` | 可选，补充资料范围、缺口或冲突说明 |
| 四个文本字段 | `plain_explanation`、`why_it_matters`、`analogy`、`project_connection` 均为非空字符串 |
| `key_points`、`common_mistakes` | 至少各一项非空字符串 |
| `formulas` | 可为空；每项至少需要 `expression`，可附 `latex`、`meaning`、`conditions`。含分式、根号、上下标、`\exp`、`\cos` 时用 `latex` 写 KaTeX 源码（不带 `$`），网页优先渲染它；`expression` 保留可直接阅读的纯文本作为降级 |
| `ai_supplement` | 可为空；有资料时用于隔离 AI 补充 |
| `practice` | 至少一项，每项包含 `task` 和 `completion` |
| `self_test` | 至少一项，每项包含 `question` 和 `answer` |
| `sources` | `source_based` 时至少一项，每项包含 `title`、`locator` |
| `resources` | 可为空；每项包含 `title`，并至少提供 `locator` 或 `url` |

网页详情分为“节点概览／学习内容／练习自测／我的笔记”四个标签。`content` 中的 `sources` 与 `resources` 折叠在“学习内容”末尾的“延伸资料与内容依据”里，不单独占用标签。自测答案默认折叠；学习卡统计、原节点状态和导出 JSON 会保留完整内容。

“我的笔记”不属于 JSON 数据结构：它由读者在页面上录入，存在浏览器 `localStorage`（键 `knowledge-map-state:v2`），按节点编号分组，可用“导入笔记”批量补录。生成地图时不要预填、伪造或覆盖读者的笔记。

## 关系 edges

```json
{"source": "N01", "target": "N02", "relation": "prerequisite", "label": "先掌握"}
```

`relation` 只使用：

- `prerequisite`：source 是 target 的前置；
- `contains`：source 包含 target；用此关系构建可折叠分支；
- `parallel`：并列；
- `contrast`：对比；
- `application`：source 应用于 target；
- `advanced`：source 通向进阶 target。

所有端点必须存在。避免自环和循环依赖；`contains` 必须形成无环结构。不要为了凑齐关系类型添加无依据连线。

## 阶段 stages

```json
{
  "id": "S1",
  "title": "入门阶段",
  "goal": "建立基本语言",
  "node_ids": ["N01", "N02"],
  "activities": ["阅读、复述、绘制关系图"],
  "practice": "用自己的话解释三个核心概念",
  "completion": "能正确复述并举出一个例子",
  "rationale": "后续节点都依赖这些基本语言"
}
```

每个阶段尽量包含全部字段。`node_ids` 必须引用已有节点。

## 辅助字段

- `confusions`：`{"title":"A 与 B","node_ids":["N01","N02"],"difference":"核心差别"}`。
- `misconceptions`：`{"title":"误区名","detail":"纠正说明"}`。
- `self_check`：`{"question":"问题","answer":"答案或判断依据"}`，至少 3 条。
- `next_nodes`：按优先级排列的节点 ID，建议 3 个。

## 渲染选项

`render_map.py --focus <节点编号>` 只在生成网页时生效，不写进 JSON：生成的网页默认打开该节点的局部视图，可在 1～3 层邻域间切换，也可点“回到全景”退出。数据文件不因此改变，更新时照旧读写原 JSON。

## 更新规则

1. 读取原 JSON，不根据聊天印象重建状态。
2. 保留未变节点的 `id`、顺序与状态。
3. 新节点使用新编号；删除节点时同步清理相关边和阶段引用。
4. 将用户反馈映射到 `status`，再渲染网页。
5. 在文字报告中单独列出新增、修改、删除项。
6. 更新学习卡时保留原有 `content`、来源与 AI 补充边界；新增资料只能促成有依据的修订，不能悄悄覆盖旧结论。
7. 可先运行 `python <skill-dir>/scripts/render_map.py --data <map.json> --validate-only` 只验证数据。
