from fastapi import APIRouter

from workout_api.treinos.catalog import (
    EQUIPAMENTOS,
    EXERCICIOS,
    LESOES_COMUNS,
    NIVEIS,
    OBJETIVOS,
    PERFIS_DEMO,
)
from workout_api.treinos.generator import gerar_plano, grupos_disponiveis
from workout_api.treinos.schemas import CatalogoOut, TreinoPlanOut, TreinoRequest

router = APIRouter()


@router.get(
    "/catalogo",
    response_model=CatalogoOut,
    summary="Catálogo de objetivos, níveis, equipamentos e perfis demo",
)
async def obter_catalogo() -> CatalogoOut:
    return CatalogoOut(
        objetivos=OBJETIVOS,
        niveis=NIVEIS,
        equipamentos=EQUIPAMENTOS,
        grupos_musculares=grupos_disponiveis(EXERCICIOS),
        lesoes_comuns=LESOES_COMUNS,
        total_exercicios=len(EXERCICIOS),
        perfis_demo=PERFIS_DEMO,
    )


@router.post(
    "/gerar",
    response_model=TreinoPlanOut,
    summary="Gera plano de treino personalizado a partir do perfil e descrição livre",
)
async def gerar_treino(payload: TreinoRequest) -> TreinoPlanOut:
    return gerar_plano(payload)
