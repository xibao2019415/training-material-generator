# 培训工坊 v1.0.1（跨平台适配）

本版本将「培训工坊」适配为标准目录包，供 Claude Code、Cursor、GitHub Copilot、Hermes 按各自的 skills 目录安装。

## 包说明

- `training-material-generator-folder-v1.0.1.zip`：外层含 `training-material-generator/` 目录，解压到 skills 根即可，适配上述四个客户端。
- `training-material-generator-standard-v1.0.1.zip`：根目录直接为 `SKILL.md` 与资源目录，供按根入口发现的客户端使用。
- `SHA256SUMS.txt`：两个发行候选包的 SHA256 校验值。

## 主要变更

- 新增跨平台安装目录对照与分层环境要求；核心脑图生成仅需 Python 3 标准库。
- 多格式导出改为「客户端技能优先 + 本地脚本降级」，明确可选依赖。
- 修复 `build_map.py` 的 `--embed-template` / `-o` 嵌入输出与 SVG 等比缩放属性。
- 去除 WorkBuddy 专属交付与内置技能直调措辞；公开包内业务示例脱敏为虚构名称。

## 校验与边界

静态包校验、ZIP 回读、脚本语法编译、四端目录级导入/HTML 导出演练全部通过；四个客户端运行时的真实发现与召唤、第三方导出依赖未实测。

## 发布前核对

- 补充开源许可证；版本号已定稿为 1.0.1（以 SKILL.md 为准，安装源元数据的 1.0.4 仅作历史来源记录）。
