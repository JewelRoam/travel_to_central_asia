# meta/SCHEMA.md — 数据模型与维护指南

> 供 agent 和人类维护者参考的数据结构定义

## 核心原则

1. **单一真相源**：`anchor.toml` 的 `departure_date` 是唯一日期锚点
2. **段内本地编号**：每个行程段使用 Day 1, Day 2... 编号，不依赖全局 D-day
3. **全局编号派生**：D-day 由 segment 顺序 × local_day 自动计算
4. **事件绑定段**：事件通过 segment_id + local_day 定位，不使用全局 D-day

## 文件职责

| 文件 | 职责 | 谁写 | 谁读 |
|------|------|------|------|
| `meta/anchor.toml` | 出发日期锚点 | 人类/agent | sync_dates.py |
| `meta/plan.toml` | 行程结构定义 | 人类/agent | sync_dates.py, agent |
| `meta/dates.toml` | 日期计算结果 | sync_dates.py | agent, 人类查询 |
| `meta/sync_dates.py` | 日期计算与渲染 | 人类/agent | — |
| `meta/SCHEMA.md` | 数据模型文档 | 人类/agent | agent |
| `days/*.md` | 行程内容 | 人类/agent | 人类阅读, sync_dates.py更新DATE_TABLE |
| `STATE.md` | 实时进度 | agent | 人类/agent |

## 数据模型

### anchor.toml

```toml
departure_date = "YYYY-MM-DD"   # 唯一需手动修改的日期
```

### plan.toml — segment

```toml
[[segment]]
id       = "segment_id"     # 唯一标识符，英文下划线格式
name     = "显示名称"        # 中文
days     = N                 # 本段天数
country  = "国家"            # 中文
file     = "days/xxx.md"    # 对应markdown文件
```

Invariants:
- `id` unique across all segments
- `days` matches Day header count in markdown file
- `file` must exist
- Segment ARRAY ORDER determines global D-day numbering

Operations:
- **换顺序**: Rearrange `[[segment]]` entries, run sync_dates.py
- **加段**: Insert new `[[segment]]`, create markdown file, run sync_dates.py
- **改天数**: Change `days`, update markdown Day headers, run sync_dates.py

### plan.toml — event

```toml
[[event]]
segment     = "segment_id"  # required: which segment
local_day   = N              # required: day within segment (1-based)
type        = "type"         # required: event type
description = "描述"         # required: Chinese
code        = "代码"         # optional: flight/train code
detail      = "详情"         # optional: schedule
note        = "备注"         # optional: important note
```

Event types:
| type | meaning | code example | detail example |
|------|---------|-------------|----------------|
| `flight` | 航班 | GJ8888+GJ8217 | PEK 10:45→HGH→ALA 21:45 |
| `train` | 火车 | Nukus-Beyneu | 05:50→19:40 |
| `bus` | 大巴/小巴 | — | Sayran→Bishkek 4~6h |
| `border_crossing` | 过境 | Korday | 陆路过境 |
| `tour` | 团游/活动 | Boszhira | 2日露营团 |
| `task` | 必办事项 | — | 买高铁票 |
| `arrival` | 到达 | — | 火车07:55到阿克套 |
| `departure` | 出发 | — | — |

Invariants:
- `segment` must reference a defined segment id
- `local_day` must be 1..segment.days
- Multiple events per (segment, local_day) allowed

### plan.toml — deadline

```toml
[[deadline]]
label       = "标识"         # unique label
offset      = N              # days from departure (negative=before)
description = "描述"
action      = "操作"         # optional
```

### dates.toml (script-generated)

```toml
departure_date = "YYYY-MM-DD"
total_days = N

[[day]]
d_day = N
date = "YYYY-MM-DD"
cn = "M月D日"
weekday = "周X"
segment = "segment_id"
local_day = N

[[deadline]]
label = "visa_kg"
offset = -8
date = "2026-05-12"
cn = "5月12日"
description = "吉尔吉斯电子签申请截止"
```

### days/*.md format

```markdown
# 段名称（国家）

<!-- SEGMENT:segment_id -->
| Day | D-day | 日期 | 星期 | 交通 |
|-----|-------|------|------|------|
| Day 1 | D1 | 5月20日 | 周三 | ✈️ GJ8888+GJ8217 |
| Day 2 | D2 | 5月21日 | 周四 | |
<!-- /SEGMENT:segment_id -->

## Day 1｜北京→阿拉木图 ✈️

(prose content)

## Day 2｜阿拉木图 🏛️

(prose content)
```

Transport emoji: ✈️ flight, 🚂 train, 🚌 bus, 🛂 border_crossing, 🎯 tour

Invariants:
- Each `## Day N` starts from 1, continuous
- `<!-- SEGMENT:id -->...<!-- /SEGMENT:id -->` wraps DATE_TABLE
- Prose uses "Day N" for within-segment references, not D-day
- Cross-segment references use filename (e.g., "→ 详见 kyrgyzstan.md")

## Common Operations

### Change departure date
1. Edit `meta/anchor.toml` departure_date
2. Run `python meta/sync_dates.py`

### Swap segment order (e.g., Uzbekistan before Kyrgyzstan)
1. Rearrange `[[segment]]` entries in plan.toml
2. Run `python meta/sync_dates.py`
3. Manually update affected days' content (arrival/departure cities, transport connections)
4. Update STATE.md segment order

### Add/remove days
1. Change segment `days` in plan.toml
2. Update markdown Day headers
3. Run `python meta/sync_dates.py`
4. Update STATE.md
