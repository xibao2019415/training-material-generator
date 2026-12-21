# training-material-generator · 培训工坊

将一个培训主题或一份业务素材，转化为可直接使用的培训材料：互动脑图 HTML 单文件、成套材料（大纲 / PPT / 讲师手册 / 学员讲义 / 考核题），以及 Word / Excel / PPT / PDF / 图片多格式导出与模板继承。

作者：韩广平 · 技能机器名：`training-material-generator` · 版本：`1.0.1`

## 适配平台

本仓库提供标准目录包，已按以下客户端的技能发现路径适配：

| 客户端 | 项目级目录 | 用户级目录 |
|---|---|---|
| Claude Code | `.claude/skills/training-material-generator` | `~/.claude/skills/training-material-generator` |
| Cursor | `.cursor/skills/training-material-generator` 或 `.agents/skills/training-material-generator` | 以当前 Cursor 的 skills 根为准 |
| GitHub Copilot | `.github/skills/training-material-generator` | 以 IDE / CLI / 云端各自配置为准 |
| Hermes | 运行 Agent 所用 home/profile 的 skills 根，常见 `~/.hermes/skills/training-material-generator` | 同左 |

四端均已完成**目录级导入与导出演练**（详见 `IMPORT-EXPORT-REPORT.md`）；真实客户端运行时的发现与召唤仍需在对应客户端内验证。WorkBuddy、Trae、Codex 需要不同的包层级或元数据，不在本发布包的目标范围内。

## 下载与安装

目标仓库：`https://github.com/xibao2019415/training-material-generator`（截至 2026-12-21 尚未创建）。

- 文件夹包（推荐，用于上述四个客户端）：`https://github.com/xibao2019415/training-material-generator/releases/latest/download/training-material-generator-folder-v1.0.1.zip`
- 根入口标准包：`https://github.com/xibao2019415/training-material-generator/releases/latest/download/training-material-generator-standard-v1.0.1.zip`
- 校验清单：`dist/SHA256SUMS.txt`

安装：解压文件夹包，把 `training-material-generator/` 整个目录放到上表对应 skills 根下，形成 `<skills-root>/training-material-generator/SKILL.md`。**不要**形成 `training-material-generator/training-material-generator/SKILL.md` 双重目录。使用根入口标准包时按目标客户端要求解压。

```bash
cd dist && sha256sum -c SHA256SUMS.txt
```

更新前先把已安装的旧版本备份到 skills 发现目录之外。

## 环境要求

- 核心能力（互动脑图 HTML、成套材料）：Python ≥3.8，仅标准库；`references/build_map.py` 与 `references/relayout_map.py` 负责数据驱动布局，无需联网或第三方包。
- 脑图生成示例：`python references/build_map.py --data data.json --embed-template assets/interactive-mindmap-template.html -o 主题-互动脑图.html`
- 多格式导出（可选）：优先使用当前客户端已加载的对应技能/插件；否则按需安装 `python-docx`、`python-pptx`、`openpyxl`、`reportlab`，以及 Node.js + Puppeteer（PDF / 图片）。
- 客户端能发现技能目录，不代表脚本运行时或降级依赖已就绪。

## 源码结构

```text
training-material-generator/
  SKILL.md                                  # 触发条件、五步流程与跨平台入口
  assets/interactive-mindmap-template.html  # 互动脑图黄金模板
  references/build_map.py                   # 数据驱动 SVG 布局生成器（支持 --embed-template）
  references/relayout_map.py                # 历史手写 SVG 重排工具
  references/training-design-guide.md       # 成套材料设计规范
  references/format-export-guide.md         # 多格式导出与模板继承指南
dist/                                       # 发行候选 ZIP 与 SHA256SUMS.txt
tests/run_client_drill.py                   # 四端目录级导入/导出演练脚本
exports/                                    # 演练产物与报告
```

## 验证边界

- 已完成：源码静态校验、两份 ZIP 回读、脚本语法编译、README 下载链接与 SHA256 离线核对、四端目录级导入与 HTML 导出演练。
- 未完成：Claude Code / Cursor / GitHub Copilot / Hermes 客户端内的真实发现与召唤；第三方导出依赖与真实培训素材端到端生成；GitHub 仓库与 Release 创建（连接器权限不足，见 `VERIFICATION.md`）。

## 授权与内容提示

- 原技能 `SKILL.md` 未声明开源许可证；公开建库前请补充 LICENSE，避免默认授权歧义。
- 已在公开候选包中把企业/制度示例替换为虚构名称（如 `示例企业`、`WH01 → LOTWH010001`）。
- 版本号已定为 `1.0.1`（以 `SKILL.md` 为准，2026-12-21 用户确认）；安装源元数据中的 `1.0.4` 仅作历史来源记录，不作为本次发行版本。

## 本地建库与发布命令（GitHub 连接器无建库权限时使用）

```bash
git init
git add .
git commit -m "Release v1.0.1: cross-platform skill packages"
git branch -M main
git remote add origin https://github.com/xibao2019415/training-material-generator.git
git push -u origin main
# 在 GitHub 网页先创建同名空仓库（不初始化 README），再执行上面的 push
# 随后用 gh 创建 Release 并上传 dist/*.zip 与 dist/SHA256SUMS.txt：
# gh release create v1.0.1 dist/*.zip dist/SHA256SUMS.txt --notes-file RELEASE-NOTES-v1.0.1.md
```
