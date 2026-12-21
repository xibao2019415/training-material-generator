# 四客户端导入 / 导出演练报告

日期：2026-12-21 · 源包：`dist/training-material-generator-folder-v1.0.1.zip`（SHA256 `6ba32bf82b0eced60b06f12a421c5340bebbff5c743eed23abe4f35e73ded907`）
复现命令：`python tests/run_client_drill.py`

## 重要边界

本机未安装 Claude Code、Cursor、GitHub Copilot CLI 或 Hermes（无对应 CLI，也无既有配置目录）。因此下表是**目录级导入与导出演练**：把 folder 包解压到各客户端约定的 skills 根，校验入口层级与全部资源字节一致，再用导入后的副本实际运行 `references/build_map.py` 生成互动脑图 HTML。它**不等于**四个客户端运行时的技能发现、召唤或权限验证，也不代表云端同步已生效。

## 逐端结果

| 客户端 | 导入目录 | 入口层级 | 资源一致 | 导出 HTML | 结果 |
|---|---|---|---|---|---|
| Claude Code | `C:\Users\Administrator\.claude\skills\training-material-generator` | 通过 | 6/6 文件一致 | `exports/claude-code/demo-mindmap.html` | 通过 |
| Cursor | `C:\Users\Administrator\.cursor\skills\training-material-generator` | 通过 | 6/6 文件一致 | `exports/cursor/demo-mindmap.html` | 通过 |
| GitHub Copilot | `D:\WorkBuddy\2026-12-21-18-01-16\.github\skills\training-material-generator` | 通过 | 6/6 文件一致 | `exports/github-copilot/demo-mindmap.html` | 通过 |
| Hermes | `C:\Users\Administrator\.hermes\skills\training-material-generator` | 通过 | 6/6 文件一致 | `exports/hermes/demo-mindmap.html` | 通过 |

导出产物相同：37203 字节，SHA256 `1fc577ae8459805f3a8c617a8a12fbed3f598e9efcd9b54622a812e7f6bf0e13`。

## 导出校验项（四端均通过）

- `build_map.py` 退出码 0，按 `--data` + `--embed-template` + `-o` 生成单文件 HTML。
- UTF-8 可读，含完整 `<svg>...</svg>`，含 `preserveAspectRatio="xMidYMid meet"`。
- 根节点、2 个分支、4 个叶子的文字全部出现在生成结果中。
- 无 `<script src=` 或 `<link rel="stylesheet"` 外部依赖，可离线打开。

## 演练中发现并修复的问题

原技能 `references/build_map.py` 的文档字符串宣称支持 `--embed-template ... -o out.html`，但 `main()` 只实现 `--data` 与 `--out`，按文档调用会直接报错。已在公开适配副本中补上 `--embed-template` / `-o` 嵌入逻辑，并给生成的 `<svg>` 加上 `preserveAspectRatio="xMidYMid meet"`（与 `SKILL.md` 规范一致）。本机原安装技能未改动。

## 待客户端内实测

- 各客户端是否自动发现该技能并响应触发词。
- 参考资源在客户端沙箱/云端同步场景下是否完整保留。
- 第三步 C 的多格式导出（需安装第三方库或 Puppeteer）。
