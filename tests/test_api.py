"""
Reglas del envío del autodiagnóstico (ver docs/REGLAS.md, R7 a R11).
Supabase y Resend están simulados (tests/conftest.py); el PDF sí se genera
de verdad con WeasyPrint, igual que en Render.
"""
import base64

ALL_NO = {f"{c}_{i}": "no" for c in
          ("traceability", "chemicals", "training", "cold_chain", "suppliers") for i in (0, 1)}


def body(email="grower@example.com", answers=None):
    return {"email": email, "certified": "no", "predio": "Granja de prueba",
            "answers": answers if answers is not None else ALL_NO}


def test_r7_envio_correcto_manda_pdf_y_registra_despues(api):
    client, db, sent, _ = api
    r = client.post("/diagnostico", json=body())
    assert r.status_code == 200
    assert r.json() == {"success": True, "overall_pct": 0}
    assert len(sent) == 1
    pdf = base64.b64decode(sent[0]["attachments"][0]["content"])
    assert pdf.startswith(b"%PDF")
    assert sent[0]["to"] == ["grower@example.com"]
    rows = db.db["reports"]
    assert len(rows) == 1 and rows[0]["overall_pct"] == 0


def test_r8_un_reporte_gratis_por_correo_sin_importar_mayusculas(api):
    client, db, sent, _ = api
    assert client.post("/diagnostico", json=body("Grower@Example.com")).status_code == 200
    r = client.post("/diagnostico", json=body("GROWER@example.com"))
    assert r.status_code == 409
    assert len(sent) == 1
    assert len(db.db["reports"]) == 1
    assert db.db["reports"][0]["email"] == "grower@example.com"


def test_r9_si_falla_el_correo_no_queda_registro(api, monkeypatch):
    client, db, sent, main = api

    def boom(_params):
        raise RuntimeError("Resend caído")

    monkeypatch.setattr(main.resend.Emails, "send", boom)
    r = client.post("/diagnostico", json=body())
    assert r.status_code == 502
    assert db.db.get("reports", []) == []


def test_r10_el_puntaje_se_recalcula_en_el_servidor(api):
    client, db, _, _ = api
    payload = body()
    payload["overall_pct"] = 100  # un navegador no puede imponer su puntaje
    r = client.post("/diagnostico", json=payload)
    assert r.json()["overall_pct"] == 0
    assert db.db["reports"][0]["overall_pct"] == 0


def test_r11_correo_invalido_se_rechaza_sin_enviar(api):
    client, db, sent, _ = api
    r = client.post("/diagnostico", json=body("no-es-un-correo"))
    assert r.status_code == 422
    assert sent == [] and db.db.get("reports", []) == []


def test_health_devuelve_la_version_desplegada(api, monkeypatch):
    client, _, _, _ = api
    assert client.get("/health").json() == {"status": "ok", "version": "desconocida"}
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abc1234")
    assert client.get("/health").json() == {"status": "ok", "version": "abc1234"}
