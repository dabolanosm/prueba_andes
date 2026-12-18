import csv
import hashlib
import io
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation


def normalize_date(value):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError("Fecha inválida")


def normalize_value(value):
    cleaned = value.strip()
    if "," in cleaned:
        if "." in cleaned:
            raise ValueError("Formato monetario ambiguo")
        cleaned = cleaned.replace(",", ".")
    elif "." in cleaned:
        raise ValueError("Formato monetario ambiguo")
    try:
        number = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError("Valor inválido") from exc
    if not number.is_finite() or number < 0:
        raise ValueError("Valor negativo o no finito")
    return format(number.normalize(), "f")


def process_csv(csv_text, lote=None):
    reader = csv.DictReader(io.StringIO(csv_text))
    required = ["Fecha", "Cliente", "Servicio", "Valor"]
    if reader.fieldnames != required:
        raise ValueError(
            f"Esquema incompatible. Se esperaba {required}; se recibió {reader.fieldnames}"
        )

    accepted = []
    rejected = []
    duplicates = []
    seen = set()

    for row_number, row in enumerate(reader, start=2):
        try:
            fecha = normalize_date(row["Fecha"])
            cliente = " ".join(row["Cliente"].strip().split())
            servicio = " ".join(row["Servicio"].strip().split())
            valor = normalize_value(row["Valor"])
            if not cliente or not servicio:
                raise ValueError("Cliente o servicio vacío")

            # Sin FacturaID real, se usa una clave compuesta solamente
            # para demostrar colisiones; no se presenta como clave final.
            candidate = (fecha, cliente.casefold(), servicio.casefold(), valor)
            if candidate in seen:
                duplicates.append({
                    "fila": row_number,
                    "clave_demo": candidate,
                    "estado": "requiere clave de factura aprobada",
                })
                continue
            seen.add(candidate)
            accepted.append({
                "fecha": fecha,
                "cliente": cliente,
                "servicio": servicio,
                "valor": valor,
            })
        except (KeyError, AttributeError, ValueError) as exc:
            rejected.append({"fila": row_number, "motivo": str(exc)})

    checksum = hashlib.sha256(csv_text.encode("utf-8")).hexdigest()
    return {
        "lote": lote or checksum,
        "filas_validas": accepted,
        "filas_rechazadas": rejected,
        "duplicados": duplicates,
        "checksum": checksum,
    }


def merge_idempotente(existing, accepted):
    def key(row):
        return (
            row["cliente"].casefold(),
            row["servicio"].casefold(),
            row["fecha"],
            row["valor"],
        )

    merged = {key(row): row.copy() for row in existing}
    for row in accepted:
        key = row["cliente"].casefold(), row["servicio"].casefold(), row["fecha"], row["valor"]
        merged[key] = row.copy()
    return list(merged.values())


def merge_por_factura(existing, accepted):
    merged = {row["FacturaID"]: row.copy() for row in existing}
    for row in accepted:
        merged[row["FacturaID"]] = row.copy()
    return list(merged.values())


def crecimiento_mensual(current, previous):
    if previous is None or previous == 0:
        return None
    return 100 * (current - previous) / previous


def main():
    sample = """Fecha,Cliente,Servicio,Valor
2026-01-10, Empresa A ,Consulta,500000
10/01/2026,Empresa A,Consulta,500000
2026-01-11,Empresa B,Examen,-20
2026-01-12,,Examen,100
"""
    result = process_csv(sample)
    print("CHECKSUM:", result["checksum"])
    print("VALIDAS:", len(result["filas_validas"]))
    print("RECHAZADAS:", len(result["filas_rechazadas"]))
    print("DUPLICADOS:", len(result["duplicados"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
