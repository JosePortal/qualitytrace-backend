"""
Preparación común de las pruebas.

Las pruebas nunca tocan Supabase ni Resend reales: se reemplazan por dobles
en memoria. Así se pueden correr en GitHub sin ninguna clave.
"""
import importlib
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def pytest_sessionfinish(session, exitstatus):
    """En GitHub (PRUEBAS_SIN_SALTOS=1) una prueba saltada cuenta como fallo.

    Así, si falta una librería en la imagen o el archivo del sitio cambia de
    lugar, la revisión queda en rojo en vez de pasar en verde sin probar.
    """
    if os.environ.get("PRUEBAS_SIN_SALTOS") != "1":
        return
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    skipped = reporter.stats.get("skipped", []) if reporter else []
    if skipped:
        reporter.write_line(
            f"ERROR: {len(skipped)} prueba(s) saltada(s); en GitHub no se permite saltar pruebas."
        )
        session.exitstatus = 1


class FakeQuery:
    """Imita la cadena supabase.table(...).select(...).eq(...).execute()."""

    def __init__(self, db, table):
        self.db = db
        self.table_name = table
        self._filters = {}
        self._insert = None

    def select(self, *_args, **_kwargs):
        return self

    def eq(self, column, value):
        self._filters[column] = value
        return self

    def insert(self, row):
        self._insert = row
        return self

    def execute(self):
        rows = self.db.setdefault(self.table_name, [])
        if self._insert is not None:
            rows.append(self._insert)
            return type("Resp", (), {"data": [self._insert]})()
        data = [
            r for r in rows if all(r.get(k) == v for k, v in self._filters.items())
        ]
        return type("Resp", (), {"data": data})()


class FakeSupabase:
    def __init__(self):
        self.db = {}

    def table(self, name):
        return FakeQuery(self.db, name)


@pytest.fixture
def api(monkeypatch):
    """Carga app.main con Supabase y Resend simulados y devuelve (cliente, doble_db, correos)."""
    pytest.importorskip("fastapi")
    pytest.importorskip("weasyprint")
    from fastapi.testclient import TestClient

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "clave-de-prueba")
    monkeypatch.setenv("RESEND_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("FROM_EMAIL", "reports@example.com")

    fake_db = FakeSupabase()
    import supabase

    monkeypatch.setattr(supabase, "create_client", lambda url, key: fake_db)

    sys.modules.pop("app.main", None)
    main = importlib.import_module("app.main")

    sent = []
    monkeypatch.setattr(main.resend.Emails, "send", lambda params: sent.append(params) or {"id": "x"})

    return TestClient(main.app), fake_db, sent, main
