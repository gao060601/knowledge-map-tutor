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
6. 可先运行 `python <skill-dir>/scripts/render_map.py --data <map.json> --validate-only` 只验证数据。
