#!/usr/bin/env python3
"""
sync_dates.py — 灵活段落系统的日期同步脚本

功能：
1. 从 plan.toml 读取段落顺序，计算每个段落的全局 D-day 映射
2. 更新各段 markdown 文件中的日期表和标题注释标注
3. 替换 [DREF:dXX] 引用标记为实际全局 D-day 信息
4. 生成 README.md 行程总览表
5. 生成 meta/dates.toml

设计原则：
- plan.toml 的 [[segment]] 顺序 = 行程顺序（改顺序即改行程）
- 各 markdown 文件只使用本地日编号（Day 1, Day 2...）
- 全局 D-day 完全由脚本派生，不在 markdown 中硬编码
- 航班/火车信息统一在 plan.toml 管理

依赖：Python 3.11+（标准库 tomllib）
"""

import re
import datetime
import sys
from pathlib import Path

import tomllib

# ============================================================
# 正则表达式
# ============================================================

WEEKDAY_CN = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

DATE_TABLE_PATTERN = re.compile(
    r'(<!--\s*DATE_TABLE_START\s*-->\n)'
    r'.*?'
    r'(<!--\s*DATE_TABLE_END\s*-->)',
    re.DOTALL
)

SEGMENT_BLOCK_PATTERN = re.compile(
    r'(<!--\s*SEGMENT:([a-z_]+)\s*-->\n)'
    r'.*?'
    r'(<!--\s*/SEGMENT:\2\s*-->)',
    re.DOTALL
)

DREF_PATTERN = re.compile(r'\[DREF:([^\]]+)\]')

# 匹配 ## Day N 标题（支持有无分隔符两种格式）
DAY_HEADER_PATTERN = re.compile(
    r'^(## Day (\d+)(?:｜.*?)?)(  *)$',
    re.MULTILINE
)

# ============================================================
# 工具函数
# ============================================================

def load_toml(path: Path) -> dict:
    with open(path, 'rb') as f:
        return tomllib.load(f)


def compute_global_mapping(segments: list, departure_str: str) -> tuple:
    """
    计算全局 D-day 映射。

    返回：
        seg_global: {segment_id: global_start_d}
        global_map: {(segment_id, local_day): global_d}
        dates: {global_d: {'date': date, 'date_cn': '...', 'weekday': '...', 'iso': '...'}}
        segment_defs: {segment_id: segment_dict}
    """
    departure = datetime.date.fromisoformat(departure_str)
    seg_global = {}
    global_map = {}
    dates = {}
    segment_defs = {}

    running_d = 1
    for seg in segments:
        seg_id = seg['id']
        days = seg['days']
        seg_start = running_d

        seg_global[seg_id] = seg_start
        segment_defs[seg_id] = {'start': seg_start, 'days': days}

        for ld in range(1, days + 1):
            d = seg_start + ld - 1
            dt = departure + datetime.timedelta(days=running_d - 1)
            dates[d] = {
                'date': dt,
                'date_cn': f"{dt.month}月{dt.day}日",
                'weekday': WEEKDAY_CN[dt.weekday()],
                'iso': dt.isoformat(),
            }
            global_map[(seg_id, ld)] = d
            running_d += 1

    return seg_global, global_map, dates, segment_defs


def global_d(seg_id: str, local_day: int, seg_global: dict, dates: dict) -> str:
    """返回全局 D-day 字符串及日期信息"""
    gd = seg_global.get(seg_id, 0) + local_day - 1
    info = dates.get(gd, {})
    return gd, info


def generate_date_table_block(seg_id: str, seg_start: int, dates: dict, days: int) -> str:
    """生成单个段落的日期表"""
    lines = ['<!-- DATE_TABLE_START -->']
    lines.append('| 本地日 | 全局日 | 日期 | 星期 |')
    lines.append('|--------|--------|------|------|')
    for ld in range(1, days + 1):
        gd = seg_start + ld - 1
        info = dates.get(gd, {})
        lines.append(f'| Day {ld} | D{gd} | {info.get("date_cn","?")} | {info.get("weekday","?")} |')
    lines.append('<!-- DATE_TABLE_END -->')
    return '\n'.join(lines) + '\n'


def generate_segment_block(seg_id: str, seg_start: int, dates: dict, days: int) -> str:
    """生成 SEGMENT 标记块（带交通信息的完整日期表）"""
    lines = [f'<!-- SEGMENT:{seg_id} -->']
    lines.append('| Day | D-day | 日期 | 星期 | 交通 |')
    lines.append('|-----|-------|------|------|------|')

    # 交通信息（从 plan.toml 的 flights/trains 获取）
    seg_flights = []
    seg_trains = []
    for fl_id, fl in plan_flights.items():
        if fl.get('segment_id') == seg_id:
            seg_flights.append(fl)
    for tr_id, tr in plan_trains.items():
        if tr.get('segment_id') == seg_id:
            seg_trains.append(tr)

    for ld in range(1, days + 1):
        gd = seg_start + ld - 1
        info = dates.get(gd, {})
        # 查找当天交通
        transport = ''
        for fl in seg_flights:
            if fl.get('segment_day') == ld:
                transport = f"✈️ {fl.get('flight_no','')}"
        for tr in seg_trains:
            if tr.get('segment_day') == ld:
                transport = f"🚂 {tr.get('route','')}"
        lines.append(f'| Day {ld} | D{gd} | {info.get("date_cn","?")} | {info.get("weekday","?")} | {transport} |')

    lines.append(f'<!-- /SEGMENT:{seg_id} -->')
    return '\n'.join(lines)


# ── 全局变量（避免层层传递，临时方案）────────────────────────
plan_flights = {}
plan_trains = {}


def update_day_file(
    filepath: Path,
    seg_id: str,
    seg_start: int,
    dates: dict,
    days: int,
    dry_run: bool = False,
) -> bool:
    """
    更新单个段落 markdown 文件：
    1. 更新 SEGMENT 标记块（包含交通信息的日期表）
    2. 在 ## Day N 标题后追加全局 D-day 标注
    3. 替换 [DREF:dXX] 引用
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # ── 1. 更新 SEGMENT 标记块 ─────────────────────────────
    new_seg_block = generate_segment_block(seg_id, seg_start, dates, days)
    if SEGMENT_BLOCK_PATTERN.search(content):
        content = SEGMENT_BLOCK_PATTERN.sub(new_seg_block, content)
    else:
        # 没有 SEGMENT 块 → 在第一个 ## Day 前插入
        first_heading = re.search(r'^## Day \d', content, re.MULTILINE)
        if first_heading:
            content = content[:first_heading.start()] + new_seg_block + '\n' + content[first_heading.start():]

    # ── 2. 替换 DATE_TABLE 块（兼容旧格式）────────────────
    new_date_table = generate_date_table_block(seg_id, seg_start, dates, days)
    if DATE_TABLE_PATTERN.search(content):
        content = DATE_TABLE_PATTERN.sub(new_date_table, content)

    # ── 3. 注解 ## Day N 标题 ────────────────────────────
    def annotate_header(m: re.Match) -> str:
        prefix = m.group(1)
        ld = int(m.group(2))
        gd = seg_start + ld - 1
        info = dates.get(gd, {})
        suffix = f"  ← (D{gd} · {info.get('date_cn','?')} {info.get('weekday','?')})"
        return prefix + suffix

    content = DAY_HEADER_PATTERN.sub(annotate_header, content)

    # ── 4. 替换 [DREF:dXX] ────────────────────────────────
    def replace_dref(m: re.Match) -> str:
        ref = m.group(1).strip()
        attr = None
        if '#' in ref:
            ref, attr = ref.split('#', 1)

        if not ref.startswith('d'):
            return m.group(0)
        try:
            gd = int(ref[1:])
        except ValueError:
            return m.group(0)

        if gd in dates:
            info = dates[gd]
            if attr == 'cn':
                return info['date_cn']
            elif attr == 'weekday':
                return info['weekday']
            elif attr == 'd':
                return f'D{gd}'
            else:
                return f'D{gd}（{info["date_cn"]} {info["weekday"]}）'
        return m.group(0)

    content = DREF_PATTERN.sub(replace_dref, content)

    if content != original:
        if dry_run:
            print(f"  [DRY-RUN] Would update: {filepath}")
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✓ Updated: {filepath}")
        return True
    else:
        print(f"  = No change: {filepath}")
        return False


def generate_overview_table(segments: list, seg_global: dict, dates: dict) -> str:
    """生成 README.md 行程总览表"""
    lines = []
    lines.append('| 天数 | 地点 | 晚数 | 亮点 |')
    lines.append('|------|------|------|------|')

    for seg in segments:
        seg_id = seg['id']
        seg_start = seg_global[seg_id]
        seg_name = seg['name']
        country = seg['country']
        short = seg.get('short', seg_name)
        days = seg['days']

        # 提取地点名
        if '·' in seg_name:
            location = seg_name.split('·')[-1].strip()
        else:
            location = seg_name

        # D 范围标签
        d_start = seg_start
        d_end = seg_start + days - 1
        d_label = f"D{d_start}-{d_end}" if d_start != d_end else f"D{d_start}"

        # 亮点（基于 seg_id 或 seg_name 判断）
        if country == 'kz':
            if 'almaty' in seg_id or '阿拉木图' in seg_name:
                highlight = "升天教堂+绿色巴扎+大阿拉木图湖管道徒步"
            else:
                highlight = "Boszhira 2日团+里海+HH867返程"
        elif country == 'kg':
            highlight = "伊塞克湖环线+松克尔湖+明库什鬼镇"
        else:
            highlight = "撒马尔罕+布哈拉+希瓦+咸海+跨国火车"

        lines.append(f'| {d_label} | {location} | {days} | {highlight} |')

    return '\n'.join(lines)


def update_readme_overview(
    filepath: Path,
    segments: list,
    seg_global: dict,
    dates: dict,
    dry_run: bool = False,
) -> bool:
    """更新 README.md 行程总览表"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content
    table = generate_overview_table(segments, seg_global, dates)
    table_rows = '\n'.join(table.split('\n')[2:]) + '\n'

    # 替换 OVERVIEW_START/END 块内的表格行
    overview_pattern = re.compile(
        r'(<!-- OVERVIEW_START -->\n)'
        r'(\|.*?\|\n\|[-|: ]*\|\n)'
        r'(.*?)?'
        r'(<!-- OVERVIEW_END -->)',
        re.DOTALL,
    )

    table_rows = generate_overview_table(segments, seg_global, dates)

    if overview_pattern.search(content):
        content = overview_pattern.sub(
            lambda m: m.group(1) + table_rows + '\n' + m.group(4),
            content
        )
    else:
        print(f"  ⚠ Could not find OVERVIEW_START/END markers in README.md")

    if content != original:
        if dry_run:
            print(f"  [DRY-RUN] Would update: {filepath}")
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✓ Updated: {filepath}")
        return True
    else:
        print(f"  = No change: {filepath}")
        return False


def generate_dates_toml(dates: dict, departure_str: str, total_days: int) -> str:
    """生成 meta/dates.toml"""
    lines = [
        f'# meta/dates.toml — 自动生成，勿手动编辑',
        f'# 由 sync_dates.py 从 anchor.toml + plan.toml 生成',
        f'# 出发日期: {departure_str}',
        '',
        f'departure_date = "{departure_str}"',
        f'total_days = {total_days}',
        '',
        '# D-day → 日期映射',
    ]

    for d in range(1, total_days + 1):
        if d in dates:
            info = dates[d]
            lines.append(f'D{d} = {{ date = "{info["iso"]}", cn = "{info["date_cn"]}", weekday = "{info["weekday"]}" }}')
        else:
            lines.append(f'D{d} = {{ date = "?", cn = "?", weekday = "?" }}')

    return '\n'.join(lines) + '\n'


# ============================================================
# 主流程
# ============================================================

def main():
    dry_run = '--dry-run' in sys.argv

    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    print(f"Project root: {project_root}")
    print(f"Mode: {'DRY-RUN' if dry_run else 'LIVE'}")
    print()

    # ── 1. 加载数据 ────────────────────────────────────────
    anchor = load_toml(script_dir / 'anchor.toml')
    plan = load_toml(script_dir / 'plan.toml')

    global plan_flights, plan_trains
    plan_flights = plan.get('flights', {})
    plan_trains = plan.get('trains', {})

    departure_str = anchor.get('departure_date', '2026-05-20')
    total_days = anchor.get('total_days', 30)
    segments = plan.get('segment', [])

    print(f"Departure: {departure_str}")
    print(f"Total days: {total_days}")
    print(f"Segments: {len(segments)}")
    print()

    # ── 2. 计算全局 D-day 映射 ──────────────────────────────
    seg_global, global_map, dates, segment_defs = compute_global_mapping(
        segments, departure_str
    )

    print("Segment → Global D mapping:")
    for seg in segments:
        seg_id = seg['id']
        start = seg_global[seg_id]
        n = seg['days']
        end = start + n - 1
        print(f"  [{seg_id}] D{start}–D{end} ({seg['name']})")
    print()

    # ── 3. 生成 dates.toml ──────────────────────────────────
    dates_toml = generate_dates_toml(dates, departure_str, total_days)
    dates_toml_path = script_dir / 'dates.toml'
    if dry_run:
        print("[DRY-RUN] Would write: meta/dates.toml")
    else:
        with open(dates_toml_path, 'w', encoding='utf-8') as f:
            f.write(dates_toml)
        print("✓ Written: meta/dates.toml")
    print()

    # ── 4. 更新各 markdown 文件 ─────────────────────────────
    print("Updating day files:")
    for seg in segments:
        seg_id = seg['id']
        fpath = project_root / seg['file']
        if not fpath.exists():
            print(f"  ⚠ File not found: {fpath}")
            continue

        # 通过 SEGMENT:id 确认文件属于哪个段落
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()

        if f'<!-- SEGMENT:{seg_id} -->' not in content and seg_id not in content:
            # 文件中没有该段落的 SEGMENT 标记 → 跳过（可能有多个段落在同一文件）
            pass

        update_day_file(
            fpath, seg_id,
            seg_global[seg_id],
            dates,
            seg['days'],
            dry_run,
        )
    print()

    # ── 5. 更新 README.md 总览表 ────────────────────────────
    print("Updating README.md overview:")
    readme_path = project_root / 'README.md'
    if readme_path.exists():
        update_readme_overview(
            readme_path,
            segments, seg_global, dates,
            dry_run,
        )
    print()

    # ── 6. 截止日期摘要 ────────────────────────────────────
    deadlines = plan.get('deadline', [])
    if deadlines:
        departure = datetime.date.fromisoformat(departure_str)
        print("Deadlines summary:")
        for dl in deadlines:
            dt = departure + datetime.timedelta(days=dl['offset'])
            offset_str = f"D{dl['offset']:+d}" if dl['offset'] != 0 else "D0"
            print(f"  {dt.month}月{dt.day}日 ({offset_str}): {dl['description']}")
        print()

    # ── 7. 关键事件摘要 ────────────────────────────────────
    events = plan.get('event', [])
    if events:
        print("Key events:")
        for ev in events:
            seg_id = ev.get('segment_id')
            local_day = ev.get('local_day', 1)
            if seg_id and seg_id in seg_global:
                gd = seg_global[seg_id] + local_day - 1
                info = dates.get(gd, {})
                print(f"  D{gd} ({info.get('date_cn','?')} {info.get('weekday','?')}): {ev['description']}")
        print()

    print("Done! ✅" if not dry_run else "Dry run complete. No files were modified.")


if __name__ == '__main__':
    main()
