#!/usr/bin/env python3
"""
build_map.py — 互动脑图数据驱动布局生成器

输入：JSON 数据（根/分支/叶子）+ 详情数据；输出：完整的脑图 SVG 内层（不含 CSS/JS/详情页）。

算法核心：
- 分支 Y = 该分支叶子组的中心 − BR_H/2
- 叶子 Y = 所属组 TOP + i × (LEAF_H + LEAF_GAP)
- 根 Y = (第一分支中心 + 最末分支中心) / 2 − ROOT_H/2
- 三列严格对齐 X_ROOT=20 / X_BR=270 / X_LEAF=530
- 组内 14px 等距、组间 30px 间隔
- 连接线：根→分支、分支→叶子全部用正交圆角折线（10px Q 曲线过渡）

用法：
  python build_map.py --data data.json --out map_svg.html
  python build_map.py --data data.json --embed-template ../assets/interactive-mindmap-template.html -o out.html

数据格式（data.json）：
{
  "title": "示例企业费用报销",
  "root": {"name": "费用报销", "sub": "操作手册全流程"},
  "branches": [
    {"name": "基础信息维护", "sub": "收款/供应商/委托/标准", "icon": "🗂️",
     "leaves": [
       {"name": "收款信息维护", "sub": "个人报销收款账户登记", "icon": "💳", "id": "base-receipt"},
       ...
     ]
    },
    ...
  ],
  "scope_note": "📌 报销标准严格按《示例企业差旅费管理办法》执行"
}

详细字段：见 SKILL.md 第三节 A。
"""
import argparse
import json
import re
import sys
from pathlib import Path


# ===== 布局常量（务必与 SKILL.md 第三节 A 第 2 条「数据驱动布局」小节保持一致） =====
LEAF_W, LEAF_H, LEAF_GAP = 300, 56, 14
BR_W, BR_H = 200, 60
ROOT_W, ROOT_H = 190, 56
GROUP_GAP = 30
X_ROOT, X_BR, X_LEAF = 20, 270, 530
TOP = 18
RIGHT_PAD = 30
BOTTOM_PAD = 90


def compute_positions(branches):
    """核心算法：返回 (br_pos, leaves_pos, svg_w, svg_h, note_y)"""
    group_heights = [
        len(b["leaves"]) * LEAF_H + (len(b["leaves"]) - 1) * LEAF_GAP
        if len(b["leaves"]) > 1
        else LEAF_H
        for b in branches
    ]

    group_tops = []
    y = TOP
    for h in group_heights:
        group_tops.append(y)
        y += h + GROUP_GAP
    total_h = y - GROUP_GAP + BOTTOM_PAD

    br_pos, leaves_pos = [], []
    for i, b in enumerate(branches):
        gtop = group_tops[i]
        gh = group_heights[i]
        bY = gtop + gh / 2 - BR_H / 2
        br_pos.append((b, bY))
        for j, leaf in enumerate(b["leaves"]):
            lY = gtop + j * (LEAF_H + LEAF_GAP)
            leaves_pos.append((leaf, lY, i))  # i = branch index for routing

    first_b_center = br_pos[0][1] + BR_H / 2
    last_b_center = br_pos[-1][1] + BR_H / 2
    root_y = (first_b_center + last_b_center) / 2 - ROOT_H / 2

    svg_w = X_LEAF + LEAF_W + RIGHT_PAD
    svg_h = total_h
    note_y = total_h - BOTTOM_PAD + 18
    return br_pos, leaves_pos, svg_w, svg_h, root_y, note_y


def elbow_path(x1, y1, x2, y2, d=10):
    """正交圆角折线：M H Q V Q H，d 是拐角 Q 曲线半径"""
    sign = 1 if y2 >= y1 else -1
    return (
        f"M{x1} {y1} H{x1+20} Q{x1+30} {y1} {x1+30} {y1+sign*d} "
        f"V{y2-sign*d} Q{x1+30} {y2} {x1+40} {y2} H{x2}"
    )


def straight_path(x1, y1, x2):
    return f"M{x1} {y1} H{x2}"


def render_root(root, y):
    return (
        f'      <g class="clickable nd nd-root" onclick="showDetail(\'root\')">\n'
        f'        <rect class="nd-box" x="{X_ROOT}" y="{y:.1f}" width="{ROOT_W}" height="{ROOT_H}" rx="12"/>\n'
        f'        <text class="th nd-title" x="{X_ROOT+95}" y="{y+21:.1f}" text-anchor="middle" dominant-baseline="central">{root["name"]}</text>\n'
        f'        <text x="{X_ROOT+95}" y="{y+42:.1f}" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#BFC5CD">{root["sub"]}</text>\n'
        f'      </g>'
    )


def render_branch(b, y, idx):
    color_cls = 'nd-' + ('b1' if idx % 2 == 0 else 'b2')
    leaf_id = b.get("id") or b["name"]
    return (
        f'      <g class="clickable nd {color_cls}" onclick="showDetail(\'{leaf_id}\')">\n'
        f'        <rect class="nd-box" x="{X_BR}" y="{y:.1f}" width="{BR_W}" height="{BR_H}" rx="12"/>\n'
        f'        <text x="{X_BR+22}" y="{y+26:.1f}" dominant-baseline="central" font-size="16">{b.get("icon","•")}</text>\n'
        f'        <text class="th nd-title" x="{X_BR+48}" y="{y+26:.1f}" dominant-baseline="central">{b["name"]}</text>\n'
        f'        <text class="ts nd-sub" x="{X_BR+22}" y="{y+45:.1f}" dominant-baseline="central">{b["sub"]}</text>\n'
        f'      </g>'
    )


def render_leaf(leaf, y, color_idx):
    color_cls = f'nd-l{(color_idx % 2) + 1}'
    leaf_id = leaf.get("id") or leaf["name"]
    return (
        f'      <g class="clickable nd {color_cls}" onclick="showDetail(\'{leaf_id}\')">\n'
        f'        <rect class="nd-box" x="{X_LEAF}" y="{y:.1f}" width="{LEAF_W}" height="{LEAF_H}" rx="10"/>\n'
        f'        <rect class="nd-bar" x="{X_LEAF+2}" y="{y+8:.1f}" width="4" height="40" rx="2"/>\n'
        f'        <text x="{X_LEAF+20}" y="{y+23:.1f}" dominant-baseline="central" font-size="15">{leaf.get("icon","•")}</text>\n'
        f'        <text class="th nd-title" x="{X_LEAF+44}" y="{y+23:.1f}" dominant-baseline="central">{leaf["name"]}</text>\n'
        f'        <text class="ts nd-sub" x="{X_LEAF+20}" y="{y+41:.1f}" dominant-baseline="central">{leaf["sub"]}</text>\n'
        f'      </g>'
    )


def build_svg_inner(data):
    """返回完整的 SVG 字符串（包含 <svg viewBox> 标签）"""
    root = data["root"]
    branches = data["branches"]
    scope_note = data.get("scope_note", "")

    br_pos, leaves_pos, svg_w, svg_h, root_y, note_y = compute_positions(branches)

    # Edges
    root_cy = root_y + ROOT_H / 2
    edges = []
    for b, by in br_pos:
        bcy = by + BR_H / 2
        edges.append(f'        <path class="edge" d="{elbow_path(X_ROOT + ROOT_W, root_cy, X_BR, bcy)}"/>')
    for i, (b, by) in enumerate(br_pos):
        bcy = by + BR_H / 2
        for leaf, ly, bi in leaves_pos:
            if bi != i:
                continue
            lcy = ly + LEAF_H / 2
            if abs(bcy - lcy) < 2:
                edges.append(f'        <path class="edge" d="{straight_path(X_BR + BR_W, bcy, X_LEAF)}"/>')
            else:
                edges.append(f'        <path class="edge" d="{elbow_path(X_BR + BR_W, bcy, X_LEAF, lcy)}"/>')

    # Assemble
    out = []
    out.append(f'<svg viewBox="0 0 {svg_w} {svg_h}" width="100%" role="img" preserveAspectRatio="xMidYMid meet" style="max-width:{svg_w}px">')
    out.append(f'  <title>{data.get("title", "")}</title>')
    out.append('')
    out.append('  <!-- 正交圆角折线连接（数据驱动布局） -->')
    out.append('  <g fill="none" stroke-width="1.5" stroke-linecap="round">')
    out.extend(edges)
    out.append('  </g>')
    out.append('')
    out.append('  <!-- 根节点 -->')
    out.append(render_root(root, root_y))
    for i, (b, by) in enumerate(br_pos):
        out.append('')
        out.append(f'  <!-- 分支：{b["name"]} -->')
        out.append(render_branch(b, by, i))
        out.append('')
        out.append('  <!-- 分支叶子 -->')
        for leaf, ly, bi in leaves_pos:
            if bi == i:
                out.append(render_leaf(leaf, ly, i))
    if scope_note:
        out.append('')
        out.append('  <!-- 底部提示条 -->')
        out.append(f'  <g class="map-note"><rect x="60" y="{note_y:.1f}" width="{svg_w-120}" height="34" rx="8"/>')
        out.append(f'    <text x="{svg_w/2:.1f}" y="{note_y+17:.1f}" text-anchor="middle" dominant-baseline="central">{scope_note}</text></g>')
    out.append('</svg>')
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser(description="互动脑图数据驱动布局生成器")
    ap.add_argument("--data", required=True, help="JSON 数据文件路径")
    ap.add_argument("--out", help="输出 SVG 文件路径（未指定 --embed-template 时必填）")
    ap.add_argument("--embed-template", help="黄金模板 HTML 路径，将生成的 SVG 嵌入后输出完整 HTML")
    ap.add_argument("-o", "--output", help="配合 --embed-template 使用的完整 HTML 输出路径")
    args = ap.parse_args()

    if not args.embed_template and not args.out:
        ap.error("未指定 --embed-template 时必须提供 --out")

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    svg = build_svg_inner(data)
    n_branches = len(data["branches"])
    n_leaves = sum(len(b["leaves"]) for b in data["branches"])

    if args.embed_template:
        template = Path(args.embed_template).read_text(encoding="utf-8")
        pattern = r'<svg\b[^>]*>.*?</svg>'
        if not re.search(pattern, template, re.DOTALL):
            print("✗ 模板中未找到可替换的 <svg> 区块", file=sys.stderr)
            sys.exit(1)
        html = re.sub(pattern, lambda _: svg, template, count=1, flags=re.DOTALL)
        target = Path(args.output or args.out or "map.html")
        target.write_text(html, encoding="utf-8")
    else:
        target = Path(args.out)
        target.write_text(svg, encoding="utf-8")

    print(f"✓ 已生成 {target}")
    print(f"  1 根 + {n_branches} 分支 + {n_leaves} 叶子 = {1+n_branches+n_leaves} 节点")
    print(f"  连接线：{n_branches + n_leaves} 条")
    print(f"  viewBox: 0 0 {LEAF_W + X_LEAF + RIGHT_PAD} x 见文件（按组数自适应）")


if __name__ == "__main__":
    main()