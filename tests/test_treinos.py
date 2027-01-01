"""
Testes do módulo gerador de treinos, endpoint /health e UI servida em /.
"""

import pytest
from fastapi.testclient import TestClient

from workout_api.main import app

client = TestClient(app)


def test_index_serve_interface_web():
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "WorkoutAPI" in res.text
    assert "/treinos/gerar" in res.text


def test_health_retorna_status_api_e_database():
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["api"] == "online"
    assert body["database"] in {"connected", "offline"}
    assert body["version"]


def test_catalogo_retorna_opcoes_e_perfis_demo():
    res = client.get("/treinos/catalogo")
    assert res.status_code == 200
    body = res.json()
    assert body["total_exercicios"] >= 30
    assert len(body["objetivos"]) == 5
    assert len(body["niveis"]) == 3
    assert len(body["perfis_demo"]) >= 3
    assert "joelho" in body["lesoes_comuns"]


@pytest.mark.parametrize(
    "objetivo,dias_semana",
    [
        ("hipertrofia", 4),
        ("emagrecimento", 3),
        ("forca", 5),
        ("condicionamento", 2),
        ("mobilidade", 3),
    ],
)
def test_gerar_treino_para_diferentes_objetivos(objetivo, dias_semana):
    payload = {
        "nome": "Teste User",
        "idade": 28,
        "sexo": "M",
        "peso_kg": 76.0,
        "altura_cm": 176.0,
        "objetivo": objetivo,
        "nivel": "intermediario",
        "dias_semana": dias_semana,
        "duracao_minutos": 50,
        "equipamentos": ["peso_corporal", "halteres", "maquinas", "cardio"],
        "lesoes_limitacoes": [],
        "descricao_livre": "",
    }
    res = client.post("/treinos/gerar", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["modo_geracao"] == "deterministico"
    assert len(body["dias"]) == dias_semana
    assert body["imc"] == 24.5
    assert body["classificacao_imc"] == "Peso adequado"
    assert "# Plano de Treino" in body["markdown"]
    assert all(len(d["exercicios"]) >= 3 for d in body["dias"])


def test_gerar_treino_adapta_lesao_joelho_e_texto_livre():
    payload = {
        "nome": "Rafael",
        "idade": 35,
        "peso_kg": 92.0,
        "altura_cm": 175.0,
        "objetivo": "emagrecimento",
        "nivel": "iniciante",
        "dias_semana": 3,
        "duracao_minutos": 40,
        "equipamentos": ["peso_corporal", "elasticos"],
        "lesoes_limitacoes": ["joelho"],
        "descricao_livre": "Tenho dor no joelho e pouco tempo em casa, sem saltos.",
    }
    res = client.post("/treinos/gerar", json=payload)
    assert res.status_code == 200
    body = res.json()
    alertas = " ".join(body["alertas_adaptacao"]).lower()
    assert "joelho" in alertas
    assert "ritmo otimizado" in alertas or "pouco tempo" in alertas or "domiciliar" in alertas

    nomes = [ex["nome"].lower() for d in body["dias"] for ex in d["exercicios"]]
    assert not any("jumping jack" in n or "burpee" in n or "afundo" in n for n in nomes)


def test_gerar_treino_sem_equipamentos_faz_fallback_peso_corporal():
    payload = {
        "nome": "Ana",
        "idade": 24,
        "peso_kg": 60.0,
        "altura_cm": 165.0,
        "objetivo": "condicionamento",
        "nivel": "iniciante",
        "dias_semana": 2,
        "duracao_minutos": 30,
        "equipamentos": [],
    }
    res = client.post("/treinos/gerar", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert any("peso corporal" in a.lower() for a in body["alertas_adaptacao"])


def test_gerar_treino_rejeita_payload_invalido():
    payload = {
        "nome": "Erro",
        "idade": 8,  # < 12
        "peso_kg": -10,
        "altura_cm": 170,
        "objetivo": "hipertrofia",
        "nivel": "iniciante",
        "campo_extra": True,
    }
    res = client.post("/treinos/gerar", json=payload)
    assert res.status_code == 422


def test_gerar_treino_detecta_env_llm_sem_falhar(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-fake-test")
    payload = {
        "nome": "LLM Hook",
        "idade": 30,
        "peso_kg": 70.0,
        "altura_cm": 175.0,
        "objetivo": "forca",
        "nivel": "intermediario",
        "dias_semana": 3,
        "duracao_minutos": 50,
    }
    res = client.post("/treinos/gerar", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert any("llm" in a.lower() for a in body["alertas_adaptacao"])
