# 验证记录（本地发布包 + 四端演练）

- 日期：2026-12-21
- 源技能：用户选定「培训工坊」，安装目录 `C:\Users\Administrator\.workbuddy\skills\training-material-generator-userhgp__skillhub`
- 发行版本：`1.0.1`（`SKILL.md` 声明，2026-12-21 用户确认定稿）；安装源元数据 `1.0.4` 仅作历史来源记录
- 适配源码：`D:\WorkBuddy\2026-12-21-18-01-16\training-material-generator`（独立副本，未改动本机已安装技能）
- 规则来源：内置 `agent-skill-publisher` v1.3.6（`build_id: 1.3.6-20261208-release`），`references/platforms.md`（2026-11-06 文档核对）、`packaging.md`、`releasing.md`

## 产物与哈希

| 产物 | profile | 入口 | 大小 | SHA256 |
|---|---|---|---|---|
| `dist/training-material-generator-folder-v1.0.1.zip` | folder | `training-material-generator/SKILL.md` | 40211 B | `6ba32bf82b0eced60b06f12a421c5340bebbff5c743eed23abe4f35e73ded907` |
| `dist/training-material-generator-standard-v1.0.1.zip` | standard | `SKILL.md` | 39875 B | `8795acb94ed36a01e73ecce9e8707b3bf523ce0d8e125c675a1f71e6872d26ab` |

## 已通过检查

1. 适配源码 `check --profile standard`：frontmatter 命名/描述/版本合规，无绝对路径、上层跳转、大小写冲突、非法文件名与凭据模式命中；6 个文件。
2. 两份 ZIP 构建后回读 `check`（folder / standard）：静态校验与 `zip_readback` 通过。
3. `python -m py_compile` 对两个 Python 脚本：语法编译通过。
4. `check_release_downloads.py README.md xibao2019415/training-material-generator dist/SHA256SUMS.txt`（离线）：README 两条最新版直链的文件名和本地 SHA256 全部匹配。
5. `sha256sum -c SHA256SUMS.txt`（`dist/` 下）：OK。
6. 四端目录级导入/导出演练（`tests/run_client_drill.py`）：Claude Code、Cursor、GitHub Copilot、Hermes 全部通过，详见 `IMPORT-EXPORT-REPORT.md`。

## GitHub 公开发布与实测（2026-12-22）

- GitHub 连接器建库两次被拒（`403 Resource not accessible by integration`，集成令牌无建仓权限），改用本地 GitHub CLI `gh 2.108.0`。
- `gh auth login --web` 在此前多次因本机代理访问 `github.com/login` 的 TLS/令牌交换中断失败；强制 HTTP/1.1（`GODEBUG=http2client=0`）后授权成功，登录账号 `xibao2019415`，令牌含 `repo` 权限。
- `gh repo create xibao2019415/training-material-generator --public --source=. --remote=origin --push`：成功，公开仓库与 `main` 分支已创建（首次提交 `8c8cc6e`）。
- `gh release create v1.0.1 ...`：成功，Release `v1.0.1` 包含 3 个资产：`training-material-generator-folder-v1.0.1.zip`（40211 B）、`training-material-generator-standard-v1.0.1.zip`（39875 B）、`SHA256SUMS.txt`（226 B）。
- 公开下载实测：`https://github.com/xibao2019415/training-material-generator/releases/latest/download/<asset>` 三个链接均 HTTP 200，下载后 SHA256 与本地 `dist/SHA256SUMS.txt` 完全一致：
  - folder：`6ba32bf82b0eced60b06f12a421c5340bebbff5c743eed23abe4f35e73ded907`
  - standard：`8795acb94ed36a01e73ecce9e8707b3bf523ce0d8e125c675a1f71e6872d26ab`
  - SHA256SUMS.txt：`8930eca05301be90e050c6c74179aba87e1512840a1b64bbb1bd28d3fd378faf`
- `check_release_downloads.py README.md xibao2019415/training-material-generator dist/SHA256SUMS.txt` 离线核对通过。

## 未执行 / 待确认

- 四个客户端运行时的真实发现与召唤：`not_verified`（本机未安装这些客户端）。
- 多格式导出第三方依赖与真实素材端到端生成：`not_run`。
- 许可证未声明：仍需人工确认（版本号已定稿 1.0.1）。

报告标记：`artifact_role: package-validation-report`，`importable_workflow: false`。
