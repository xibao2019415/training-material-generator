# Changelog

## 1.0.1（跨平台适配发布包筹备）

- 以技能源码为基准制作独立适配副本，不改动本机已安装技能。
- 在 `SKILL.md` 新增「跨平台运行环境与入口」，明确 Claude Code、Cursor、GitHub Copilot、Hermes 的安装目录与分层依赖。
- 将 WorkBuddy 专属表述（`present_files`、内置技能直调等）调整为「优先使用客户端已提供技能/插件，否则走本地脚本降级」的中性描述，补充降级依赖清单。
- 同步更新 `references/format-export-guide.md` 的技术路线与交付自检清单。
- 修复 `references/build_map.py` 文档与实现不一致：补齐 `--embed-template` / `-o` 完整 HTML 嵌入输出，并给生成的 `<svg>` 加 `preserveAspectRatio="xMidYMid meet"`。
- 公开候选包内企业/制度示例脱敏为虚构名称（示例企业、WH01 → LOTWH010001 等）；剔除技能市场安装元数据与未引用图标。
- 产出 `folder` 与 `standard` 候选包、`SHA256SUMS.txt`，完成四端目录级导入/导出演练（`tests/run_client_drill.py`，见 `IMPORT-EXPORT-REPORT.md`）。

### 未完成

- GitHub 建库与 Release 上传：连接器 `403 Resource not accessible by integration`，重新授权被跳过；已提供本地建库命令。
- 客户端运行时发现/召唤、多格式导出第三方依赖实测；许可证声明（版本号已定稿为 1.0.1，以 SKILL.md 为准）。
