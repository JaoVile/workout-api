# 🏋️ WorkoutAPI — Gerador Inteligente de Treinos & API REST

[![CI](https://github.com/JaoVile/workout-api/actions/workflows/ci.yml/badge.svg)](https://github.com/JaoVile/workout-api/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-4169e1?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ed?logo=docker&logoColor=white)](https://www.docker.com)

> **🇺🇸 [English](#-english) | 🇧🇷 [Português](#-português-br)**

![Demo WorkoutAPI](./docs/screenshots/demo.gif)

---

## 🇺🇸 English

**WorkoutAPI** combines an **async REST API** (athletes, categories, and training centers backed by FastAPI + SQLAlchemy Async + PostgreSQL + Alembic) with an integrated **Personalized Workout Generator web app** served at `/`.

The generator runs **100% deterministically with zero paid API keys required** — and starts even in standalone mode when PostgreSQL is offline. An optional LLM hook detects `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` if configured.

### ✨ Highlights
- **Integrated dark-mode web app (`/`)**: 1-click demo profiles, physical stats form, equipment & injury chips, free-text description, BMI & estimated calorie range, day tabs, interactive checklist, copy as Markdown, Print/PDF export, and `localStorage` history.
- **Safety-aware deterministic engine**: filters contraindicated exercises from declared injuries or free text (e.g., *knee*, *lower back*, *shoulder*, *wrist*, *elbow*, *ankle*) and falls back cleanly when equipment is limited.
- **Resilient FastAPI `lifespan`**: boots cleanly without blocking when PostgreSQL is unavailable; live status exposed at `GET /health`.
- **Full CRUD REST API**: pagination (`fastapi-pagination`), search filters (`?nome=`, `?cpf=`), integrity error handling (`303` on duplicate CPF), and Alembic migrations.

### 📸 Gallery

| Workout Generator Form | Generated Plan & Adaptation Alerts | Swagger OpenAPI (`/docs`) |
| :---: | :---: | :---: |
| ![Form](./docs/screenshots/app-form.png) | ![Plan](./docs/screenshots/workout-plan.png) | ![Swagger](./docs/screenshots/swagger.png) |

### 🏗️ Architecture

```mermaid
flowchart LR
  User["Browser / Client"] --> UI["Web App SPA<br/>GET /"]
  UI --> Health["GET /health"]
  UI --> Cat["GET /treinos/catalogo"]
  UI --> Gen["POST /treinos/gerar"]
  Gen --> Engine["Deterministic Engine<br/>workout_api/treinos/generator.py"]
  Engine -. "Optional env key" .-> LLM["OPENAI_API_KEY / ANTHROPIC_API_KEY"]
  User --> CRUD["/atletas · /categorias · /centros_treinamento"]
  CRUD --> DB[("PostgreSQL 14<br/>SQLAlchemy Async + Alembic")]
```

### 🔌 Main Endpoints

| Method | Path | Description | Postgres required? |
| :---: | --- | --- | :---: |
| `GET` | `/` | Personalized workout generator web UI | No |
| `GET` | `/health` | API status + live PostgreSQL connectivity check | No |
| `GET` | `/docs` | Interactive Swagger OpenAPI documentation | No |
| `GET` | `/treinos/catalogo` | Objectives, levels, equipment, injuries & demo profiles | No |
| `POST` | `/treinos/gerar` | Generates a personalized weekly workout plan + Markdown | No |
| `POST / GET` | `/atletas/` | Create / paginated list (`?nome=`, `?cpf=`) | Yes |
| `GET / PATCH / DELETE` | `/atletas/{id}` | Retrieve, update, or remove an athlete | Yes |
| `POST / GET` | `/categorias/` | Create / list categories (`GET /{id}`) | Yes |
| `POST / GET` | `/centros_treinamento/` | Create / list training centers (`GET /{id}`) | Yes |

### 🚀 Quick Start

#### 1. Standalone mode (Workout Generator UI — no Postgres needed)
```bash
git clone https://github.com/JaoVile/workout-api.git
cd workout-api
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn workout_api.main:app --host 0.0.0.0 --port 8000 --reload
```
Open `http://127.0.0.1:8000` for the web app or `http://127.0.0.1:8000/docs` for Swagger.

#### 2. Full stack with Docker Compose (API + PostgreSQL)
```bash
docker compose up --build
```
Optional migrations:
```bash
make run-migrations
```

#### 3. Standalone Docker image
```bash
docker build -t workout-api .
docker run -p 8000:8000 workout-api
```

### 🧪 Tests & Lint
```bash
pip install -r requirements-dev.txt
ruff check workout_api/treinos workout_api/main.py workout_api/routers.py workout_api/configs workout_api/contrib/dependencies.py tests/test_app.py tests/test_treinos.py
pytest
```

### 🚢 Deployment Notes
- Configure `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` to enable the athlete/category/training center CRUD routes.
- Optionally set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` for future LLM enrichment (never required for the core generator).
- Works out of the box on Docker-capable platforms (Railway, Fly.io, Render, or any VM) because `Dockerfile` ships with a default `CMD`.

---

## 🇧🇷 Português (BR)

A **WorkoutAPI** une uma **API REST assíncrona** (atletas, categorias e centros de treinamento com FastAPI + SQLAlchemy Async + PostgreSQL + Alembic) a um **aplicativo web Gerador de Treinos Personalizados** servido diretamente em `/`.

O gerador funciona de forma **100% determinística e sem nenhuma chave paga obrigatória** — e sobe mesmo em modo standalone quando o PostgreSQL está desligado. Um gancho opcional detecta `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` caso você queira evoluir com LLM.

### ✨ Destaques
- **Interface web dark-mode integrada (`/`)**: perfis demo em 1 clique, formulário de características físicas, chips de equipamentos e lesões, descrição livre, cálculo de IMC e faixa calórica, abas por dia, checklist interativo, cópia em Markdown, impressão/PDF e histórico em `localStorage`.
- **Motor determinístico com foco em segurança**: filtra exercícios contraindicados a partir de lesões ou texto livre (ex.: *joelho*, *lombar*, *ombro*, *punho*, *cotovelo*, *tornozelo*) e faz fallback automático para peso corporal quando faltam equipamentos.
- **`lifespan` resiliente no FastAPI**: inicia sem travar quando o Postgres está offline; status real disponível em `GET /health`.
- **CRUD REST completo**: paginação (`fastapi-pagination`), filtros (`?nome=`, `?cpf=`), tratamento de integridade (`303` em CPF duplicado) e migrations Alembic.

### 🗄️ Modelagem Entidade-Relacionamento (MER)
![MER](./mer.jpg "Modelagem de entidade e relacionamento")

### 🚀 Execução rápida

```bash
# Modo standalone (UI + Gerador de Treinos, sem precisar de Postgres)
pip install -r requirements.txt
uvicorn workout_api.main:app --host 0.0.0.0 --port 8000 --reload

# Stack completa (API + PostgreSQL 14 via Docker)
docker compose up --build
```

Acesse:
- **App Gerador de Treinos:** http://127.0.0.1:8000
- **Swagger UI:** http://127.0.0.1:8000/docs
- **Healthcheck:** http://127.0.0.1:8000/health

### 🧪 Testes e lint
```bash
pip install -r requirements-dev.txt
ruff check workout_api/treinos workout_api/main.py workout_api/routers.py workout_api/configs workout_api/contrib/dependencies.py tests/test_app.py tests/test_treinos.py
pytest
```

### ⚠️ Aviso
Os planos de treino são gerados automaticamente para fins educacionais e demonstrativos. Consulte um profissional de educação física antes de iniciar programas intensos.

> Base original proposta pela [Digital Innovation One (DIO)](https://dio.me), expandida com gerador inteligente de treinos, interface web integrada, testes automatizados, lint e deploy resiliente.

## 📄 Licença / License
Distribuído sob licença [MIT](./LICENSE).
