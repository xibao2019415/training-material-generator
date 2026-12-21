#!/usr/bin/env python3
"""
relayout_map.py — 修复历史手写 SVG 脑图布局

用法：
  python relayout_map.py input.html -o output.html
  python relayout_map.py input.html --inplace  # 直接覆盖原文件

工作原理：
  1. 解析 HTML 中所有 <g class="clickable nd nd-xxx"> 节点
  2. 按文档顺序重建 分支-叶子 分组（遇到新分支就开始新组）
  3. 用 build_map 的同款算法重算坐标
  4. 重写 SVG 内层（edges + nodes），保留 onclick / CSS / JS / details 数据
"""
import argparse
import re
import sys
from pathlib import Path

# 内联布局常量（与 build_map.py 同步）
LEAF_W, LEAF_H, LEAF_GAP = 300, 56, 14
BR_W, BR_H = 200, 60
ROOT_W, ROOT_H = 190, 56
GROUP_GAP = 30
X_ROOT, X_BR, X_LEAF = 20, 270, 530
TOP = 18
RIGHT_PAD = 30
BOTTOM_PAD = 90


def compute_positions(branches):
    group_heights = [
        len(b["leaves"]) * LEAF_H + (len(b["leaves"]) - 1) * LEAF_GAP
        if len(b["leaves"]) > 1
        else LEAF_H
        for b in branches
    ]
    group_tops, y = [], TOP
    for h in group_heights:
        group_tops.append(y)
        y += h + GROUP_GAP
    total_h = y - GROUP_GAP + BOTTOM_PAD

    br_pos, leaves_pos = [], []
    for i, b in enumerate(branches):
        gtop, gh = group_tops[i], group_heights[i]
        bY = gtop + gh / 2 - BR_H / 2
        br_pos.append((b, bY))
        for j, leaf in enumerate(b["leaves"]):
            leaves_pos.append((leaf, gtop + j * (LEAF_H + LEAF_GAP), i))

    first_b_center = br_pos[0][1] + BR_H / 2
    last_b_center = br_pos[-1][1] + BR_H / 2
    root_y = (first_b_center + last_b_center) / 2 - ROOT_H / 2
    svg_w = X_LEAF + LEAF_W + RIGHT_PAD
    note_y = total_h - BOTTOM_PAD + 18
    return br_pos, leaves_pos, svg_w, total_h, root_y, note_y


def elbow_path(x1, y1, x2, y2, d=10):
    sign = 1 if y2 >= y1 else -1
    return (
        f"M{x1} {y1} H{x1+20} Q{x1+30} {y1} {x1+30} {y1+sign*d} "
        f"V{y2-sign*d} Q{x1+30} {y2} {x1+40} {y2} H{x2}"
    )


def straight_path(x1, y1, x2):
    return f"M{x1} {y1} H{x2}"


def extract_nodes(src):
    """从 HTML 中抽取所有 nd 节点，按文档顺序返回 [root, b1, l1, l1, ..., b2, l1, ...]"""
    pat = re.compile(
        r'<g class="clickable nd nd-(\w+)"[^>]*?onclick="(showDetail\([^)]*\))"[^>]*?>(.*?)</g>',
        re.DOTALL,
    )
    nodes = []
    for m in pat.finditer(src):
        typ = m.group(1)
        onclick = m.group(2)
        body = m.group(3)
        title_m = re.search(r'class="th nd-title"[^>]*>(.*?)</text>', body, re.DOTALL)
        sub_m = re.search(r'class="ts nd-sub"[^>]*>(.*?)</text>', body, re.DOTALL)
        if not title_m:
            title_m = re.search(r'class="th nd-title"[^>]*>(.*?)</text>', body, re.DOTALL)
        # emoji/icon
        icon_m = re.search(r'<text[^>]*font-size="(?:15|16)"[^>]*>([^<]+)</text>', body)
        if not icon_m:
            icon_m = re.search(r'<text x="\d+" y="\d+"[^>]*font-size="(?:15|16)"[^>]*>([^<]+)</text>', body)
        # root 副标题（无 nd-sub class）
        root_sub_m = re.search(
            r'<text[^>]*fill="#BFC5CD"[^>]*>(.*?)</text>', body, re.DOTALL
        )
        nodes.append({
            "type": typ, "onclick": onclick,
            "name": re.sub(r"<[^>]+>", "", title_m.group(1)) if title_m else "",
            "sub": re.sub(r"<[^>]+>", "", sub_m.group(1)) if sub_m else (root_sub_m.group(1) if root_sub_m else ""),
            "icon": icon_m.group(1).strip() if icon_m else "•",
        })
    return nodes


def rebuild_svg(src, nodes):
    """用算法坐标重写 SVG 内层，返回 (new_src, info_str)"""
    root = next((n for n in nodes if n["type"] == "root"), None)
    branches_data, leaves_data = [], []
    cur_branch, cur_leaves = None, []
    for n in nodes:
        if n["type"] == "root":
            continue
        if n["type"] in ("b1", "b2"):
            if cur_branch:
                branches_data.append(cur_branch)
                leaves_data.append(cur_leaves)
            cur_branch = {"name": n["name"], "sub": n["sub"], "icon": n["icon"], "onclick": n["onclick"], "_type": n["type"]}
            cur_leaves = []
        elif n["type"] in ("l1", "l2"):
            cur_leaves.append({"name": n["name"], "sub": n["sub"], "icon": n["icon"], "onclick": n["onclick"]})
    if cur_branch:
        branches_data.append(cur_branch)
        leaves_data.append(cur_leaves)
    branches = [{"name": b["name"], "sub": b["sub"], "icon": b["icon"], "leaves": ls, "onclick": b.get("onclick", "")} for b, ls in zip(branches_data, leaves_data)]

    br_pos, leaves_pos, svg_w, svg_h, root_y, note_y = compute_positions(branches)

    # Edges
    edges = []
    root_cy = root_y + ROOT_H / 2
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

    # Assemble inner
    def render_root(n, y):
        return (
            f'      <g class="clickable nd nd-root" onclick="{n["onclick"]}">\n'
            f'        <rect class="nd-box" x="{X_ROOT}" y="{y:.1f}" width="{ROOT_W}" height="{ROOT_H}" rx="12"/>\n'
            f'        <text class="th nd-title" x="{X_ROOT+95}" y="{y+21:.1f}" text-anchor="middle" dominant-baseline="central">{n["name"]}</text>\n'
            f'        <text x="{X_ROOT+95}" y="{y+42:.1f}" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#BFC5CD">{n["sub"]}</text>\n'
            f'      </g>'
        )

    def render_branch(b, y, idx, type_cls):
        return (
            f'      <g class="clickable nd {type_cls}" onclick="{b["onclick"]}">\n'
            f'        <rect class="nd-box" x="{X_BR}" y="{y:.1f}" width="{BR_W}" height="{BR_H}" rx="12"/>\n'
            f'        <text x="{X_BR+22}" y="{y+26:.1f}" dominant-baseline="central" font-size="16">{b["icon"]}</text>\n'
            f'        <text class="th nd-title" x="{X_BR+48}" y="{y+26:.1f}" dominant-baseline="central">{b["name"]}</text>\n'
            f'        <text class="ts nd-sub" x="{X_BR+22}" y="{y+45:.1f}" dominant-baseline="central">{b["sub"]}</text>\n'
            f'      </g>'
        )

    def render_leaf(leaf, y, color_idx):
        color_cls = f'nd-l{(color_idx % 2) + 1}'
        return (
            f'      <g class="clickable nd {color_cls}" onclick="{leaf["onclick"]}">\n'
            f'        <rect class="nd-box" x="{X_LEAF}" y="{y:.1f}" width="{LEAF_W}" height="{LEAF_H}" rx="10"/>\n'
            f'        <rect class="nd-bar" x="{X_LEAF+2}" y="{y+8:.1f}" width="4" height="40" rx="2"/>\n'
            f'        <text x="{X_LEAF+20}" y="{y+23:.1f}" dominant-baseline="central" font-size="15">{leaf["icon"]}</text>\n'
            f'        <text class="th nd-title" x="{X_LEAF+44}" y="{y+23:.1f}" dominant-baseline="central">{leaf["name"]}</text>\n'
            f'        <text class="ts nd-sub" x="{X_LEAF+20}" y="{y+41:.1f}" dominant-baseline="central">{leaf["sub"]}</text>\n'
            f'      </g>'
        )

    new_inner = []
    new_inner.append('      <!-- 正交圆角折线连接（由 relayout_map.py 算法重排） -->')
    new_inner.append('      <g fill="none" stroke-width="1.5" stroke-linecap="round">')
    new_inner.extend(edges)
    new_inner.append('      </g>')
    new_inner.append('')
    new_inner.append('      <!-- 根节点 -->')
    new_inner.append(render_root(root, root_y))
    for i, ((b, by), orig_b) in enumerate(zip(br_pos, branches_data)):
        new_inner.append('')
        new_inner.append(f'      <!-- 分支：{b["name"]} -->')
        new_inner.append(render_branch(b, by, i, 'nd-' + orig_b["_type"]))
        new_inner.append('')
        new_inner.append(f'      <!-- 分支叶子 -->')
        for leaf, ly, bi in leaves_pos:
            if bi == i:
                new_inner.append(render_leaf(leaf, ly, i))

    # 底部提示条（保留原有的 note 文字，提取第一段 📌 文字）
    note_m = re.search(r'<text x="\d+(?:\.\d+)?" y="\d+(?:\.\d+)?" text-anchor="middle"[^>]*>([^<]*📌[^<]*)</text>', src)
    note_text = note_m.group(1) if note_m else "📌 全局口径请参见底部说明"
    new_inner.append('')
    new_inner.append('      <!-- 底部提示条 -->')
    new_inner.append(f'      <g class="map-note"><rect x="60" y="{note_y:.1f}" width="{svg_w-120}" height="34" rx="8"/>')
    new_inner.append(f'        <text x="{svg_w/2:.1f}" y="{note_y+17:.1f}" text-anchor="middle" dominant-baseline="central">{note_text}</text></g>')

    new_svg_inner = '\n'.join(new_inner)

    # 替换 svg 内层
    g_start = src.find('<g fill="none" stroke-width="1.5" stroke-linecap="round">')
    if g_start < 0:
        # 没有 edges group，从 svg 后面第一个节点开始替换
        svg_open_m = re.search(r'<svg[^>]*>', src)
        g_start = svg_open_m.end() if svg_open_m else 0
    end_svg = src.find('</svg>')
    before_svg = src[:g_start]
    after_svg = src[end_svg:]

    before_svg = re.sub(r'viewBox="0 0 \d+ \d+"', f'viewBox="0 0 {svg_w} {svg_h}"', before_svg)
    before_svg = re.sub(r'max-width:\d+px', f'max-width:{svg_w}px', before_svg)

    new_src = before_svg + new_svg_inner + '\n    ' + after_svg

    info = (
        f"viewBox=0 0 {svg_w} {svg_h}, "
        f"1 root + {len(br_pos)} branches + {len(leaves_pos)} leaves, "
        f"{len(edges)} edges"
    )
    return new_src, info


def main():
    ap = argparse.ArgumentParser(description="修复历史手写 SVG 脑图布局")
    ap.add_argument("input", help="输入 HTML 路径")
    ap.add_argument("-o", "--output", help="输出 HTML 路径")
    ap.add_argument("--inplace", action="store_true", help="直接覆盖输入文件")
    args = ap.parse_args()

    src = Path(args.input).read_text(encoding="utf-8")
    nodes = extract_nodes(src)
    if not nodes:
        print(f"✗ 未在 {args.input} 中找到 nd 节点")
        sys.exit(1)

    new_src, info = rebuild_svg(src, nodes)

    if args.inplace:
        out = args.input
    else:
        out = args.output or args.input.replace(".html", "-relayout.html")

    Path(out).write_text(new_src, encoding="utf-8")
    print(f"✓ 已 {'覆盖' if args.inplace else '生成'} {out}")
    print(f"  {info}")


if __name__ == "__main__":
    main()