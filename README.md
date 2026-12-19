# knowledge-map-tutor · 知识地图学习助手

把任何陌生领域或新技能，变成一张**分层、可交互、能追踪掌握度**的知识地图。

它不只给你一份目录或书单，而是同时交付五件事：领域全景、知识关系、学习路径、实践任务、掌握度追踪。缺任何一项都算没做完。

> A skill that turns an unfamiliar field or skill into a layered, interactive knowledge map with domain overview, knowledge relations, learning path, practice tasks and mastery tracking.

## 为什么需要它

自学新领域最容易掉进的坑，不是资料不够，而是：

- 一上来就堆术语，建立不起整体框架；
- 知识点之间的关系是假的，按目录顺序学，卡在真正的前置概念上；
- 学完不知道能干什么，没有可验证的掌握标准；
- 收藏了一堆课程，却没有一条能走通的路径。

这个 skill 把这些问题拆成固定的工作流和输出契约，强制每张地图都成立。

## 核心能力

| 能力 | 说明 |
|---|---|
| 四层知识结构 | L1 领域全景 / L2 核心模块 / L3 学习节点 / L4 拓展节点 |
| 六类真实关系 | 前置依赖、组成、并列、对比、应用、进阶，拒绝按目录连线 |
| 可验证掌握标准 | 一律写成“能解释／能辨析／能操作／能完成／能检查” |
| 四阶段学习闭环 | 入门 → 核心 → 实践 → 进阶，每阶段都有练习与验收 |
| 三张 Mermaid 视图 | 领域全景图、学习路径图、当前模块局部图，均可直接渲染 |
| 交互式 HTML 地图 | 缩放、拖动、折叠分支、搜索筛选、点击看详情、状态更新、进度导出 |
| 增量更新 | 保留节点编号与掌握状态，只改相关分支，并列出增删改 |
| 原理入门模式 | 用户只想“知道什么是什么”时，优先给直白解释、类比与易混辨析 |

## 目录结构

```text
knowledge-map-tutor/
├── SKILL.md                          # 主流程：任务路由、建图、可视化、更新
├── references/
│   ├── output-contract.md            # 11 项固定报告结构、默认假设模板、Mermaid 规范
│   ├── map-schema.md                 # 地图 JSON 数据规范（节点/关系/阶段/自测）
│   └── example-map.json              # 可直接运行的完整示例
├── scripts/
│   └── render_map.py                 # 校验 JSON 并渲染离线交互式 HTML
└── assets/
    └── knowledge-map-template.html   # 无外部依赖的地图模板（原生 JS + SVG）
```

## 安装

把整个 `knowledge-map-tutor` 文件夹放进你的 Skill 目录（不同客户端路径不同，通常是 `workspace/.user_skills/`）。文件夹本身就是完整的 skill，不需要构建。

```bash
git clone https://github.com/gao060601/knowledge-map-tutor.git
```

依赖：Python 3.9+，仅用标准库。渲染脚本无需第三方包。

## 使用

直接用自然语言触发：

- 帮我画一张机器学习的知识地图
- 我零基础想学弹性动力学，先建立原理级认知
- 帮我规划数据分析的学习路径
- 这些知识点之间是什么关系
- 根据我的掌握情况更新这张知识地图

生成交互式地图（也可以让 Agent 自动调用）：

```bash
# 只校验数据
python scripts/render_map.py --data references/example-map.json --validate-only

# 生成离线 HTML
python scripts/render_map.py --data references/example-map.json --output map.html
```

脚本会检查节点编号唯一性、关系端点是否存在、`contains`/`prerequisite` 是否成环、阶段与节点引用是否一致，并在 `summary` 过长或掌握标准不可验证时给出提醒。

渲染出的 HTML 是单文件、离线可用的：无 CDN、无框架、无构建。支持滚轮缩放、拖拽平移、双击折叠分支、按重要程度/类型/掌握状态筛选，以及导出带最新状态的 JSON。

## 设计取舍

**先结构，后资料。** 资料会过期，结构不会。地图主干正确之后，换教材只需替换叶子节点。

**拒绝虚构依赖。** 没有依据的前置关系比没有关系更糟，它会让学习者卡在错误的位置。

**掌握标准必须可观察。** “理解了”无法验收，“能用自己的话解释包裹相位，并举一个解包裹失败的反例”可以。

**颜色之外必须有冗余编码。** 形状、线型、文字标记同时表达重要程度与关系类型，避免只靠颜色传意。

**尽量不推倒重来。** 更新时保留节点编号与状态，只改相关分支，让地图可以长期迭代。

## 适用与不适用

适合：进入新领域、学新技能、梳理已有知识、规划学习路径、检查知识体系缺口。

不适合：单个概念解释、单题解答、资料翻译、纯课程推荐——这些不需要一张地图。

## License

[MIT](LICENSE)
