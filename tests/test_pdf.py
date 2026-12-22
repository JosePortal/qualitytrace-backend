"""El informe PDF se arma con la plantilla actual para un resultado mixto."""
import os

import pytest

from app.logic.diagnostico import compute_assessment

TEMPLATES = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "templates")


def test_pdf_se_genera_con_brechas_y_verdes():
    weasyprint = pytest.importorskip("weasyprint")
    from jinja2 import Environment, FileSystemLoader

    resultado = compute_assessment({
        "traceability_0": "yes", "traceability_1": "yes",
        "chemicals_0": "partial", "chemicals_1": "no",
    })
    html = Environment(loader=FileSystemLoader(TEMPLATES)).get_template("reporte.html").render(
        fecha="22 December 2026", predio="Granja de prueba", resultado=resultado)
    assert "Granja de prueba" in html
    pdf = weasyprint.HTML(string=html, base_url=TEMPLATES).write_pdf()
    assert pdf.startswith(b"%PDF") and len(pdf) > 1000
