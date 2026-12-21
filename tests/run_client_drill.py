#!/usr/bin/env python3
"""Directory-level import/export drill for the four target clients.

This verifies package layout, resource integrity and a real mindmap export
from each installed copy. It does NOT prove runtime discovery or invocation
inside Claude Code, Cursor, GitHub Copilot or Hermes.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP_PATH = ROOT / "dist" / "training-material-generator-folder-v1.0.1.zip"
SOURCE = ROOT / "training-material-generator"
EXPORTS = ROOT / "exports"
BACKUPS = ROOT / "backups"
NAME = "training-material-generator"
EXPECTED_FILES = {
    "SKILL.md",
    "assets/interactive-mindmap-template.html",
    "references/build_map.py",
    "references/relayout_map.py",
    "references/training-design-guide.md",
    "references/format-export-guide.md",
}

CLIENTS = {
    "claude-code": Path("C:/Users/Administrator/.claude/skills"),
    "cursor": Path("C:/Users/Administrator/.cursor/skills"),
    "github-copilot": ROOT / ".github/skills",
    "hermes": Path("C:/Users/Administrator/.hermes/skills"),
}

DEMO = {
    "title": "示例企业费用报销培训",
    "root": {"name": "费用报销", "sub": "全流程操作手册"},
    "branches": [
        {
            "name": "基础维护", "sub": "收款→供应商", "icon": "🗂️",
            "leaves": [
                {"name": "收款账户", "sub": "登记个人收款账户", "icon": "💳", "id": "base-receipt"},
                {"name": "供应商档案", "sub": "维护供应商基础信息", "icon": "🏢", "id": "base-vendor"},
            ],
        },
        {
            "name": "单据报销", "sub": "申请→审核→付款", "icon": "🧾",
            "leaves": [
                {"name": "报销申请", "sub": "员工提交费用单据", "icon": "📝", "id": "claim-apply"},
                {"name": "财务审核", "sub": "核对标准与票据", "icon": "✅", "id": "claim-audit"},
            ],
        },
    ],
    "scope_note": "📌 口径示例：以虚构《示例企业差旅费管理办法》为准",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    report = {"zip": ZIP_PATH.name, "zip_sha256": digest(ZIP_PATH), "clients": {}}
    with zipfile.ZipFile(ZIP_PATH) as zf:
        zip_files = {n.split("/", 1)[1] for n in zf.namelist() if "/" in n}

    for client, skills_root in CLIENTS.items():
        record = {"skills_root": str(skills_root), "steps": {}, "passed": False}
        target = skills_root / NAME
        try:
            skills_root.mkdir(parents=True, exist_ok=True)
            if target.exists():
                stamp = datetime.now().strftime("%Y%m%d%H%M%S")
                backup = BACKUPS / f"{client}-{NAME}-{stamp}"
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(target, backup)
                shutil.rmtree(target)
                record["steps"]["backup_existing"] = str(backup)

            with zipfile.ZipFile(ZIP_PATH) as zf:
                zf.extractall(skills_root)
            record["steps"]["import"] = "passed"

            imported = {p.relative_to(target).as_posix(): p for p in target.rglob("*") if p.is_file()}
            record["steps"]["entry_layout"] = (
                "passed" if (target / "SKILL.md").is_file()
                and not (target / NAME).exists()
                and set(imported) == EXPECTED_FILES == zip_files
                else "failed"
            )
            integrity = all(
                imported[rel].read_bytes() == (SOURCE / rel).read_bytes()
                for rel in EXPECTED_FILES
            )
            record["steps"]["resource_integrity"] = "passed" if integrity else "failed"

            out_dir = EXPORTS / client
            out_dir.mkdir(parents=True, exist_ok=True)
            data_file = out_dir / "demo-data.json"
            data_file.write_text(json.dumps(DEMO, ensure_ascii=False, indent=2), encoding="utf-8")
            html_file = out_dir / "demo-mindmap.html"
            proc = subprocess.run(
                [
                    sys.executable, str(target / "references" / "build_map.py"),
                    "--data", str(data_file),
                    "--embed-template", str(target / "assets" / "interactive-mindmap-template.html"),
                    "-o", str(html_file),
                ],
                capture_output=True, text=True, encoding="utf-8",
            )
            html = html_file.read_text(encoding="utf-8") if html_file.exists() else ""
            checks = {
                "exit_code_zero": proc.returncode == 0,
                "utf8_html": bool(html),
                "has_svg": "<svg" in html and "</svg>" in html,
                "preserve_aspect_ratio": 'preserveAspectRatio="xMidYMid meet"' in html,
                "has_all_nodes": all(
                    s in html for s in ["费用报销", "基础维护", "单据报销", "收款账户", "财务审核"]
                ),
                "no_external_script_or_css": (
                    "<script src=" not in html and '<link rel="stylesheet"' not in html
                ),
            }
            record["steps"]["export"] = checks
            record["export_file"] = str(html_file)
            record["export_bytes"] = html_file.stat().st_size if html_file.exists() else 0
            record["export_sha256"] = digest(html_file) if html_file.exists() else None
            record["passed"] = (
                record["steps"]["entry_layout"] == "passed"
                and record["steps"]["resource_integrity"] == "passed"
                and all(checks.values())
            )
        except Exception as exc:
            record["steps"]["error"] = f"{type(exc).__name__}: {exc}"
        report["clients"][client] = record

    out = ROOT / "exports" / "drill-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if all(c["passed"] for c in report["clients"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
