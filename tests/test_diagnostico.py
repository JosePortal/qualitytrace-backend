"""
Reglas del cálculo del autodiagnóstico (ver docs/REGLAS.md, R1 a R5).
Estas pruebas fijan lo que el sistema hace hoy: si alguna falla después de un
cambio, el cambio alteró el resultado que recibe el agricultor.
"""
from app.logic.diagnostico import CATEGORIES, COVERAGE_PCT, compute_assessment

CAT_IDS = [c["id"] for c in CATEGORIES]


def answers(value_by_cat):
    """value_by_cat: {"traceability": ("yes", "no"), ...}; lo no dado queda sin responder."""
    out = {}
    for cat, vals in value_by_cat.items():
        for i, v in enumerate(vals):
            out[f"{cat}_{i}"] = v
    return out


def by_id(result):
    return {b["id"]: b for b in result["breakdown"]}


def test_r1_todo_si_da_100_y_todo_verde():
    r = compute_assessment(answers({c: ("yes", "yes") for c in CAT_IDS}))
    assert r["overall_pct"] == 100
    assert all(b["status"] == "green" for b in r["breakdown"])
    assert r["tally"] == {"Major": 0, "Minor": 0, "ok": 5}


def test_r1_todo_no_da_0_y_todo_rojo():
    r = compute_assessment(answers({c: ("no", "no") for c in CAT_IDS}))
    assert r["overall_pct"] == 0
    assert all(b["status"] == "red" for b in r["breakdown"])
    # 3 categorías Major (trazabilidad, químicos, cadena de frío) y 2 Minor
    assert r["tally"] == {"Major": 3, "Minor": 2, "ok": 0}


def test_r2_puntos_si_2_parcial_1_no_0():
    r = compute_assessment(answers({c: ("partial", "partial") for c in CAT_IDS}))
    assert r["overall_pct"] == 50


def test_r3_umbrales_de_color():
    # 3 de 4 puntos = 75% -> verde; 2 de 4 = 50% -> ámbar; 1 de 4 = 25% -> rojo
    r = by_id(compute_assessment(answers({
        "traceability": ("yes", "partial"),
        "chemicals": ("yes", "no"),
        "training": ("partial", "no"),
    })))
    assert r["traceability"]["status"] == "green"
    assert r["chemicals"]["status"] == "amber"
    assert r["training"]["status"] == "red"


def test_r4_sin_responder_o_valor_raro_cuenta_como_no():
    r = by_id(compute_assessment({"traceability_0": "yes", "traceability_1": "quizas"}))
    assert r["traceability"]["status"] == "amber"  # 2 de 4
    assert r["chemicals"]["status"] == "red"       # sin respuestas


def test_r5_brecha_trae_texto_accion_y_form_segun_color():
    r = by_id(compute_assessment(answers({"traceability": ("no", "no"), "chemicals": ("yes", "no")})))
    assert r["traceability"]["form"] == "Form – F13 Harvest, packing and dispatch record"
    assert r["chemicals"]["form"] == "Form – F4 Chemical inventory"
    assert "text" in r["traceability"] and "action" in r["traceability"]
    # ámbar trae su propio texto y acción, distintos de los del rojo
    chem = next(c for c in CATEGORIES if c["id"] == "chemicals")["gaps"]["amber"]
    assert r["chemicals"]["text"] == chem["text"]
    assert r["chemicals"]["action"] == chem["action"]


def test_r5_verde_no_trae_brecha():
    r = by_id(compute_assessment(answers({"suppliers": ("yes", "yes")})))
    assert r["suppliers"]["status"] == "green"
    assert "form" not in r["suppliers"]


def test_cobertura_declarada():
    r = compute_assessment({})
    assert (r["elements_covered"], r["total_elements"], COVERAGE_PCT) == (6, 19, 32)


def test_redondeo_del_total():
    # 7 de 20 puntos = 35%
    r = compute_assessment(answers({
        "traceability": ("yes", "yes"), "chemicals": ("yes", "partial"),
    }))
    assert r["overall_pct"] == 35
