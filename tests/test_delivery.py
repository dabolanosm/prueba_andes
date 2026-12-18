import math
import re
import sqlite3
import unittest
import zipfile
from PIL import Image
from pathlib import Path
import importlib.util


ROOT = Path(__file__).resolve().parents[1]
DELIVERY = ROOT / "entregable"


class DeliveryStructureTests(unittest.TestCase):
    def test_six_exercise_folders_exist(self):
        expected = [
            "01-arquitectura",
            "02-pipeline",
            "03-sql-modelado",
            "04-bigquery",
            "05-devops",
            "06-caso-analitico",
        ]
        self.assertEqual(
            sorted(path.name for path in DELIVERY.iterdir() if path.is_dir() and path.name not in {"anexos", "codigo"}),
            sorted(expected),
        )
        for folder in expected:
            readme = DELIVERY / folder / "README.md"
            self.assertTrue(readme.is_file(), f"Falta {readme}")

    def test_pdf_section_blocks_are_present(self):
        checks = {
            "01-arquitectura": ["## Situación", "## Actividades", "## Arquitectura propuesta", "## Cómo se garantiza la escalabilidad", "## Cómo se garantiza la seguridad", "## Cómo se garantiza la disponibilidad", "## Cómo se garantiza el gobierno de datos"],
            "02-pipeline": ["## Arquitectura propuesta", "## Herramientas GCP utilizadas", "## Flujo de procesamiento", "## Manejo de errores", "## Estrategia de monitoreo"],
            "03-sql-modelado": ["## Consulta 1 — Facturación total por cliente", "## Consulta 2 — Cliente con mayor facturación", "## Modelo dimensional propuesto", "## Tablas hechas y dimensiones"],
            "04-bigquery": ["## Qué se revisaría inicialmente", "## Cómo se optimizaría la tabla", "## Cuándo usar particionamiento", "## Cuándo usar clustering", "## Cuándo usar tablas materializadas", "## Cuándo usar vistas"],
            "05-devops": ["## Gestión de ambientes DEV, QA y PROD", "## Estrategia de versionamiento", "## Herramientas de CI/CD en GCP", "## Manejo de parámetros", "## Manejo de secretos"],
            "06-caso-analitico": ["## Modelo de datos requerido", "## Reglas de negocio", "## Automatización diaria", "## Calidad del indicador"],
        }
        for folder, headings in checks.items():
            text = (DELIVERY / folder / "README.md").read_text(encoding="utf-8")
            for heading in headings:
                with self.subTest(folder=folder, heading=heading):
                    self.assertIn(heading, text)

    def test_local_markdown_links_resolve(self):
        broken = []
        for markdown in ROOT.rglob("*.md"):
            if ".git" in markdown.parts or "continuation-checkpoints" in markdown.parts:
                continue
            for match in re.finditer(r"\[[^\]]+\]\(([^)#]+(?:#[^)]*)?)\)", markdown.read_text(encoding="utf-8")):
                target = match.group(1).split("#", 1)[0]
                if not target or re.match(r"https?://", target):
                    continue
                target_path = (markdown.parent / target.replace("/", "\\")).resolve()
                if not target_path.exists():
                    broken.append(f"{markdown.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [], "Hay enlaces Markdown rotos:\n" + "\n".join(broken))


class SqlAndGrowthTests(unittest.TestCase):
    def test_pipeline_normalizes_rejects_and_detects_duplicates(self):
        module_path = DELIVERY / "codigo" / "pipeline_facturacion.py"
        spec = importlib.util.spec_from_file_location("pipeline_facturacion", module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        csv_text = """Fecha,Cliente,Servicio,Valor
2026-01-10,Empresa A,Consulta,500000
10/01/2026,Empresa A,Consulta,500000
2026-01-11,Empresa B,Examen,-20
2026-01-12,,Examen,100
"""
        result = module.process_csv(csv_text)
        self.assertEqual(len(result["filas_validas"]), 1)
        self.assertEqual(len(result["filas_rechazadas"]), 2)
        self.assertEqual(len(result["duplicados"]), 1)

    def test_pipeline_normalization_is_not_ambiguous_and_merges_are_idempotent(self):
        module_path = DELIVERY / "codigo" / "pipeline_facturacion.py"
        spec = importlib.util.spec_from_file_location("pipeline_facturacion", module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        with self.assertRaises(ValueError):
            module.normalize_value("500.123")
        self.assertEqual(module.normalize_value("500000"), "500000")
        self.assertEqual(module.normalize_value("500,123"), "500.123")
        with self.assertRaises(ValueError):
            module.normalize_value("500.123,45")

        accepted = [{
            "fecha": "2026-01-10",
            "cliente": "Empresa A",
            "servicio": "Consulta",
            "valor": "500000",
        }]
        first = module.merge_idempotente([], accepted)
        second = module.merge_idempotente(first, accepted)
        self.assertEqual(len(first), 1)
        self.assertEqual(second, first)

        self.assertEqual(module.crecimiento_mensual(120, 100), 20)
        self.assertIsNone(module.crecimiento_mensual(120, None))
        self.assertIsNone(module.crecimiento_mensual(120, 0))

    def test_customer_totals_from_sample_rows(self):
        connection = sqlite3.connect(":memory:")
        connection.executescript(
            """
            CREATE TABLE Clientes (ClienteID INTEGER PRIMARY KEY, Nombre TEXT);
            CREATE TABLE Facturacion (FacturaID INTEGER PRIMARY KEY, ClienteID INTEGER, Valor INTEGER);
            INSERT INTO Clientes VALUES (1, 'Empresa A'), (2, 'Empresa B');
            INSERT INTO Facturacion VALUES (100, 1, 500000), (101, 1, 250000), (102, 2, 800000);
            """
        )
        rows = connection.execute(
            """
            SELECT c.ClienteID, c.Nombre, COALESCE(SUM(f.Valor), 0)
            FROM Clientes c
            LEFT JOIN Facturacion f ON f.ClienteID = c.ClienteID
            GROUP BY c.ClienteID, c.Nombre
            ORDER BY 3 DESC
            """
        ).fetchall()
        connection.close()

        self.assertEqual(rows, [(2, "Empresa B", 800000), (1, "Empresa A", 750000)])

    def test_growth_rejects_zero_and_missing_previous_month(self):
        def growth(current, previous):
            if previous is None or previous == 0:
                return None
            return 100 * (current - previous) / previous

        self.assertEqual(growth(120, 100), 20.0)
        self.assertIsNone(growth(120, None))
        self.assertIsNone(growth(120, 0))


class RepositorySafetyTests(unittest.TestCase):
    def test_context_and_shutdown_files_are_not_deliverable(self):
        forbidden_files = {".mcp.json", "plan_ataque_prueba_tecnica_gcp.md", "respuesta_prueba_tecnica_gcp.md"}
        for name in forbidden_files:
            self.assertFalse((DELIVERY / name).exists())

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for entry in ["docs/", "scripts/", "continuation-checkpoints/", ".mcp.json", ".vscode/", "plan_ataque_prueba_tecnica_gcp.md", "respuesta_prueba_tecnica_gcp.md"]:
            self.assertIn(entry, gitignore)

    def test_repo_has_no_pdf_or_private_token_pattern(self):
        for pdf in ROOT.rglob("*.pdf"):
            self.fail(f"El PDF no debe copiarse al repositorio: {pdf}")

        token_pattern = re.compile(r"ghp_[A-Za-z0-9]{20,}")
        for file in ROOT.rglob("*"):
            if not file.is_file() or ".git" in file.parts:
                continue
            if file.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".zip"}:
                continue
            try:
                content = file.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            self.assertIsNone(token_pattern.search(content), f"Token privado detectado en {file.relative_to(ROOT)}")

    def test_personal_start_and_context_are_not_published(self):
        self.assertFalse((ROOT / "START.md").exists())
        forbidden_dirs = ["docs", "scripts", "continuation-checkpoints", ".vscode"]
        for name in forbidden_dirs:
            self.assertFalse((ROOT / name).exists(), f"No debe publicarse el directorio local {name}")
        self.assertFalse((ROOT / ".mcp.json").exists())
        self.assertFalse((ROOT / "plan_ataque_prueba_tecnica_gcp.md").exists())
        self.assertFalse((ROOT / "respuesta_prueba_tecnica_gcp.md").exists())


class DownloadPackageTests(unittest.TestCase):
    def test_download_zip_contains_only_the_six_readmes_index_and_pngs(self):
        package = ROOT / "entregable" / "prueba-tecnica-gcp.zip"
        self.assertTrue(package.is_file(), f"No existe el paquete descargable: {package}")
        with zipfile.ZipFile(package, "r") as archive:
            names = set(archive.namelist())
            expected = {
                "entregable/README.md",
                "entregable/anexos/README.md",
                "entregable/codigo/README.md",
                "entregable/codigo/pipeline_facturacion.py",
                "entregable/codigo/sql_clientes_facturacion.sql",
                "entregable/01-arquitectura/README.md",
                "entregable/02-pipeline/README.md",
                "entregable/03-sql-modelado/README.md",
                "entregable/04-bigquery/README.md",
                "entregable/05-devops/README.md",
                "entregable/06-caso-analitico/README.md",
                "entregable/anexos/01-arquitectura-gcp.png",
                "entregable/anexos/02-pipeline-facturacion.png",
                "entregable/anexos/03-modelo-dimensional.png",
                "entregable/anexos/04-estrategia-bigquery.png",
                "entregable/anexos/05-cicd-datos.png",
                "entregable/anexos/06-modelo-indicador.png",
            }
            self.assertEqual(names, expected)

            for name in names:
                if name.endswith(".md"):
                    content = archive.read(name).decode("utf-8")
                    self.assertNotIn("ghp_", content)
                    self.assertNotRegex(content.lower(), r"<[^>]*script")

    def test_png_annexes_are_real_readable_images(self):
        annexes = ROOT / "entregable" / "anexos"
        expected = [
            "01-arquitectura-gcp.png",
            "02-pipeline-facturacion.png",
            "03-modelo-dimensional.png",
            "04-estrategia-bigquery.png",
            "05-cicd-datos.png",
            "06-modelo-indicador.png",
        ]
        for name in expected:
            path = annexes / name
            with self.subTest(name=name):
                self.assertTrue(path.is_file(), f"Falta el anexo {name}")
                with Image.open(path) as image:
                    image.verify()
                with Image.open(path) as image:
                    self.assertEqual(image.format, "PNG")
                    self.assertGreaterEqual(image.width, 1200)
                    self.assertGreaterEqual(image.height, 800)


if __name__ == "__main__":
    unittest.main()
