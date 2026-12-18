import argparse
import json
from pathlib import Path


def evaluate(git_report, pdf_report):
    all_findings = []
    for report in (git_report, pdf_report):
        all_findings.extend(report.get("findings", []))

    critical = sum(item["severity"] == "critical" for item in all_findings)
    errors = sum(item["severity"] == "error" for item in all_findings)
    approved = critical == 0 and errors == 0
    return {
        "agent": "evaluador",
        "status": "approved" if approved else "rejected",
        "summary": {
            "findings": len(all_findings),
            "critical": critical,
            "errors": errors,
        },
        "decision": "publicable" if approved else "corregir_y_repetir",
        "findings": all_findings,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--git-report", type=Path, required=True)
    parser.add_argument("--pdf-report", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    git_report = json.loads(args.git_report.read_text(encoding="utf-8"))
    pdf_report = json.loads(args.pdf_report.read_text(encoding="utf-8"))
    result = evaluate(git_report, pdf_report)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
