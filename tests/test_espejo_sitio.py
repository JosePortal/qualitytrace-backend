"""
Regla R6: el cuestionario del sitio (tools/self-assessment.html, repo
joseportal.github.io) y el cálculo del backend describen las mismas
categorías. Están escritos dos veces, en JavaScript y en Python; esta prueba
avisa cuando uno cambia y el otro no.

Necesita la ruta al sitio en la variable FRONTEND_PATH (GitHub Actions la
descarga sola). Sin ella, la prueba se salta.
"""
import os
import re

import pytest

from app.logic.diagnostico import CATEGORIES

FRONTEND = os.environ.get("FRONTEND_PATH", "")
HTML_FILE = os.path.join(FRONTEND, "tools", "self-assessment.html")

pytestmark = pytest.mark.skipif(
    not os.path.isfile(HTML_FILE), reason="FRONTEND_PATH no apunta al repo del sitio"
)


def _js():
    with open(HTML_FILE, encoding="utf-8") as f:
        return f.read()


def _block(js, name):
    m = re.search(r"const %s = (\[|\{)(.*?)\n(\]|\});" % name, js, re.S)
    assert m, f"No encontré 'const {name}' en el sitio"
    return m.group(2)


def _site_categories():
    body = _block(_js(), "categories")
    cats = []
    for chunk in re.split(r"\n  \},?", body):
        idm = re.search(r"id: '([^']+)'", chunk)
        if not idm:
            continue
        get = lambda k: re.search(r"%s: '([^']+)'" % k, chunk).group(1)
        qs = re.search(r"questions: \[(.*?)\]", chunk, re.S).group(1)
        n_q = len(re.findall(r"^\s*['\"]", qs, re.M))
        cats.append({"id": idm.group(1), "label": get("label"), "element": get("element"),
                     "severity": get("severity"), "n_questions": n_q})
    return cats


def _site_gaps(name):
    body = _block(_js(), name)
    pat = re.compile(
        r"(\w+): \{\s*red: (['\"])(.*?)\2,\s*amber: (['\"])(.*?)\4\s*\}", re.S
    )
    return {m.group(1): {"red": m.group(3), "amber": m.group(5)} for m in pat.finditer(body)}


def test_r6_mismas_categorias_en_el_mismo_orden():
    site = _site_categories()
    back = [{k: c[k] for k in ("id", "label", "element", "severity", "n_questions")}
            for c in CATEGORIES]
    assert site == back


def test_r6_mismo_form_por_brecha():
    site = _site_gaps("gapForm")
    back = {c["id"]: {s: c["gaps"][s]["form"] for s in ("red", "amber")} for c in CATEGORIES}
    assert site == back


def test_r6_misma_accion_por_brecha():
    site = _site_gaps("gapAction")
    back = {c["id"]: {s: c["gaps"][s]["action"] for s in ("red", "amber")} for c in CATEGORIES}
    assert site == back


@pytest.mark.xfail(
    strict=True,
    reason="Diferencia conocida al 22/12/2026: proveedores ámbar dice 'They are reviewed' "
           "en el sitio y 'They're reviewed' en el PDF. Ver cambios/2026-12-22-ruta-de-pruebas.md",
)
def test_r6_mismo_texto_de_brecha():
    site = _site_gaps("gapText")
    back = {c["id"]: {s: c["gaps"][s]["text"] for s in ("red", "amber")} for c in CATEGORIES}
    assert site == back
