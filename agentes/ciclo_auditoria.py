import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reportes-auditoria")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    git_report = args.output_dir / "auditor_git.json"
    pdf_report = args.output_dir / "auditor_pdf.json"
    final_report = args.output_dir / "evaluacion_final.json"

    run([sys.executable, "agentes/auditor_git.py", "--output", str(git_report)])
    run([sys.executable, "agentes/auditor_pdf.py", "--pdf", str(args.pdf), "--output", str(pdf_report)])
    code = run([
        sys.executable,
        "agentes/evaluador.py",
        "--git-report", str(git_report),
        "--pdf-report", str(pdf_report),
        "--output", str(final_report),
    ])

    final = json.loads(final_report.read_text(encoding="utf-8"))
    print(f"\nDECISION: {final['decision']}")
    return 0 if final["status"] == "approved" else 1


if __name__ == "__main__":
    raise SystemExit(main())
