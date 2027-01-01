from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Objetivo = Literal[
    "hipertrofia",
    "emagrecimento",
    "forca",
    "condicionamento",
    "mobilidade",
]

Nivel = Literal["iniciante", "intermediario", "avancado"]

Sexo = Literal["M", "F", "outro"]

Equipamento = Literal[
    "peso_corporal",
    "halteres",
    "barra",
    "maquinas",
    "cabos",
    "elasticos",
    "kettlebell",
    "cardio",
]


class TreinoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nome: str = Field(default="Atleta", min_length=1, max_length=80)
    idade: int = Field(ge=12, le=100, description="Idade em anos")
    sexo: Sexo | None = Field(default=None, description="Sexo opcional (M, F ou outro)")
    peso_kg: float = Field(gt=20, le=350, description="Peso corporal em kg")
    altura_cm: float = Field(gt=100, le=250, description="Altura em centímetros")
    objetivo: Objetivo
    nivel: Nivel
    dias_semana: int = Field(default=4, ge=2, le=6, description="Dias disponíveis por semana")
    duracao_minutos: int = Field(default=50, ge=20, le=150, description="Duração da sessão em minutos")
    equipamentos: list[Equipamento] = Field(
        default_factory=lambda: ["peso_corporal", "halteres", "maquinas"],
        description="Equipamentos disponíveis para o treino",
    )
    lesoes_limitacoes: list[str] = Field(
        default_factory=list,
        max_length=12,
        description="Lesões ou limitações declaradas (ex.: joelho, lombar, ombro)",
    )
    descricao_livre: str = Field(
        default="",
        max_length=1000,
        description="Descrição livre do objetivo, rotina, preferências ou restrições",
    )


class ExercicioOut(BaseModel):
    nome: str
    grupo_muscular: str
    equipamento: str
    series: int
    repeticoes: str
    descanso_seg: int
    rpe: str
    dica_execucao: str
    adaptacao: str | None = None


class DiaTreinoOut(BaseModel):
    id: str
    dia_label: str
    titulo: str
    foco: str
    duracao_estimada_min: int
    aquecimento: str
    exercicios: list[ExercicioOut]
    finalizacao: str


class OpcaoLabel(BaseModel):
    id: str
    label: str
    descricao: str = ""


class PerfilDemoOut(BaseModel):
    id: str
    titulo: str
    subtitulo: str
    payload: TreinoRequest


class CatalogoOut(BaseModel):
    objetivos: list[OpcaoLabel]
    niveis: list[OpcaoLabel]
    equipamentos: list[OpcaoLabel]
    grupos_musculares: list[str]
    lesoes_comuns: list[str]
    total_exercicios: int
    perfis_demo: list[PerfilDemoOut]


class TreinoPlanOut(BaseModel):
    gerado_em: str
    modo_geracao: Literal["deterministico", "llm"]
    nome: str
    imc: float
    classificacao_imc: str
    faixa_calorica_estimada: str
    objetivo: Objetivo
    nivel: Nivel
    dias_semana: int
    duracao_minutos: int
    divisao_nome: str
    resumo: str
    alertas_adaptacao: list[str]
    dias: list[DiaTreinoOut]
    markdown: str
