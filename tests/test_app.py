"""
Smoke test do wiring da aplicação.

Importa a app FastAPI e confere que os módulos de rota e endpoints de infra
foram registrados com seus prefixos.
"""

from workout_api.main import app


def _paths():
    schema_paths = set(app.openapi()["paths"].keys())
    direct_paths = {p for route in app.routes if (p := getattr(route, "path", None))}
    return schema_paths | direct_paths


def test_app_tem_titulo():
    assert app.title == "WorkoutApi"


def test_rotas_dos_modulos_registradas():
    paths = _paths()
    assert "/" in paths
    assert "/health" in paths
    assert any(p.startswith("/treinos") for p in paths)
    assert any(p.startswith("/atletas") for p in paths)
    assert any(p.startswith("/categorias") for p in paths)
    assert any(p.startswith("/centros_treinamento") for p in paths)
