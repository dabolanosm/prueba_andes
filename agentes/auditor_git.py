import argparse
import json
import re
import subprocess
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = {
    "START.md",
    ".mcp.json",
    "plan_ataque_prueba_tecnica_gcp.md",
    "respuesta_prueba_tecnica_gcp.md",
}
FORBIDDEN_DIRS = {"docs", "scripts", "continuation-checkpoints", ".vscode", ".github"}


def git(*args):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    ).stdout


def audit():
    findings = []
    tracked = set(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
    try:
        pending = set(git("diff", "--name-only", "--cached").splitlines())
        pending.update(git("diff", "--name-only").splitlines())
    except subprocess.CalledProcessError:
        pending = set()

    published = tracked | pending
    for name in sorted(published):
        if name in FORBIDDEN or name.startswith("continuation-checkpoints/"):
            findings.append({"severity": "critical", "code": "PRIVATE_CONTEXT", "detail": name})
        first = name.split("/", 1)[0]
        if first in FORBIDDEN_DIRS:
            findings.append({"severity": "critical", "code": "PRIVATE_DIRECTORY", "detail": name})

    for markdown in ROOT.rglob("*.md"):
        if ".git" in markdown.parts:
            continue
        text = markdown.read_text(encoding="utf-8")
        if re.search(r"ghp_[A-Za-z0-9]{20,}", text):
            findings.append({"severity": "critical", "code": "SECRET", "detail": str(markdown.relative_to(ROOT))})
        for match in re.finditer(r"\[[^\]]+\]\(([^)#]+)\)", text):
            target = match.group(1)
            if re.match(r"https?://", target):
                continue
            resolved = (markdown.parent / target.replace("/", "\\")).resolve()
            if not resolved.exists():
                findings.append({
                    "severity": "error",
                    "code": "BROKEN_LINK",
                    "detail": f"{markdown.relative_to(ROOT)} -> {target}",
                })

    for png in (ROOT / "entregable" / "anexos").glob("*.png"):
        try:
            with Image.open(png) as image:
                image.verify()
            with Image.open(png) as image:
                if image.width < 1200 or image.height < 800:
                    findings.append({
                        "severity": "error",
                        "code": "PNG_SIZE",
                        "detail": f"{png.name}: {image.width}x{image.height}",
                    })
        except Exception as exc:
            findings.append({"severity": "critical", "code": "INVALID_PNG", "detail": f"{png.name}: {exc}"})

    for pdf in ROOT.rglob("*.pdf"):
        findings.append({"severity": "critical", "code": "PDF_IN_REPO", "detail": str(pdf.relative_to(ROOT))})

    critical = sum(item["severity"] == "critical" for item in findings)
    errors = sum(item["severity"] == "error" for item in findings)
    return {
        "agent": "auditor_git",
        "status": "approved" if not findings else "rejected",
        "summary": {"findings": len(findings), "critical": critical, "errors": errors},
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
