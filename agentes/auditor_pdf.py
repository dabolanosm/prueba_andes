import argparse
import json
import re
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]

REQUIRED = {
    "objetivo": ["competencias técnicas", "arquitectura de datos", "GCP"],
    "ejercicio_1": ["Diseño de Arquitectura de Datos", "Escalabilidad", "Seguridad", "Disponibilidad", "Gobierno de datos", "Diagrama de arquitectura"],
    "ejercicio_2": ["Diseño de Pipeline de Datos", "Arquitectura propuesta", "Herramientas GCP utilizadas", "Manejo de errores", "Monitoreo"],
    "ejercicio_3": ["SQL y Modelado Analítico", "facturación total por cliente", "mayor facturación", "modelo dimensional", "hechos", "dimensiones"],
    "ejercicio_4": ["Optimización en BigQuery", "500 millones", "Particionamiento", "Clustering", "Tablas materializadas", "Vistas"],
    "ejercicio_5": ["Automatización y DevOps de Datos", "DEV", "QA", "PROD", "versionamiento", "CI/CD", "Secretos"],
    "ejercicio_6": ["Caso Analítico", "exámenes ocupacionales", "cliente, sede y mes", "crecimiento", "Calidad del indicador"],
}


def normalize(text):
    return re.sub(r"\s+", " ", text).casefold()


def audit(pdf_path):
    if not pdf_path or not pdf_path.is_file():
        return {
            "agent": "auditor_pdf",
            "status": "rejected",
            "summary": {"findings": 1, "critical": 1, "errors": 0},
            "findings": [{"severity": "critical", "code": "PDF_NOT_FOUND", "detail": str(pdf_path)}],
        }

    document = pymupdf.open(pdf_path)
    text = normalize("\n".join(page.get_text() for page in document))
    document.close()

    findings = []
    for section, terms in REQUIRED.items():
        missing = [term for term in terms if normalize(term) not in text]
        if missing:
            findings.append({
                "severity": "critical",
                "code": "PDF_TERM_NOT_FOUND",
                "detail": f"{section}: {', '.join(missing)}",
            })

    delivery = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "entregable").rglob("*.md")
    ).casefold()

    response_terms = {
        "arquitectura": ["escala", "seguridad", "disponibilidad", "gobierno"],
        "pipeline": ["duplicados", "cuarentena", "monitoreo", "idempotente"],
        "sql": ["empresa b", "750.000", "800.000", "hecho", "dimensión"],
        "bigquery": ["particion", "clustering", "materializada", "vistas"],
        "devops": ["dev", "qa", "prod", "git", "secret"],
        "caso": ["examen", "crecimiento", "mes anterior", "calidad"],
    }
    for area, terms in response_terms.items():
        missing = [term for term in terms if term not in delivery]
        if missing:
            findings.append({
                "severity": "error",
                "code": "DELIVERY_TERM_MISSING",
                "detail": f"{area}: {', '.join(missing)}",
            })

    critical = sum(item["severity"] == "critical" for item in findings)
    errors = sum(item["severity"] == "error" for item in findings)
    return {
        "agent": "auditor_pdf",
        "status": "approved" if not findings else "rejected",
        "summary": {"findings": len(findings), "critical": critical, "errors": errors},
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.pdf)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
