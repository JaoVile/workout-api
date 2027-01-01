import os
from collections.abc import Iterable
from datetime import UTC, datetime

from workout_api.treinos.catalog import EXERCICIOS, ExerciseDef
from workout_api.treinos.schemas import (
    DiaTreinoOut,
    ExercicioOut,
    TreinoPlanOut,
    TreinoRequest,
)

LEVEL_RANK = {"iniciante": 0, "intermediario": 1, "avancado": 2}

INJURY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "joelho": ("joelho", "patela", "menisco", "lca", "condromalacia", "condromalácia", "impacto", "salto"),
    "lombar": ("lombar", "coluna", "hernia", "hérnia", "ciatico", "ciático", "dor nas costas"),
    "ombro": ("ombro", "manguito", "bursite", "tendinite no ombro"),
    "punho": ("punho", "pulso", "tunel do carpo", "túnel do carpo"),
    "cotovelo": ("cotovelo", "epicondilite"),
    "tornozelo": ("tornozelo", "entorse", "aquiles"),
}

INJURY_TIPS: dict[str, str] = {
    "joelho": "Exercícios de alto impacto ou carga compressiva excessiva no joelho foram substituídos por opções estáveis.",
    "lombar": "Movimentos com grande sobrecarga axial na coluna foram removidos; priorize estabilidade do core e apoios.",
    "ombro": "Pressões e puxadas de risco articular foram filtradas; mantenha cotovelos a ~45° e inclua trabalho escapular.",
    "punho": "Variações que exigem extensão acentuada do punho foram evitadas; prefira pegada neutra.",
    "cotovelo": "Isoladores com maior estresse no cotovelo foram filtrados; reduza a carga se sentir desconforto.",
    "tornozelo": "Exercícios com impacto unilateral no tornozelo foram substituídos por opções bilaterais/estáveis.",
}

OBJECTIVE_PRESETS = {
    "forca": {"series_comp": 4, "series_iso": 3, "reps_comp": "4-6", "reps_iso": "8-10", "rest_comp": 150, "rest_iso": 90, "rpe": "RPE 8-9"},
    "hipertrofia": {"series_comp": 4, "series_iso": 3, "reps_comp": "8-12", "reps_iso": "10-15", "rest_comp": 75, "rest_iso": 60, "rpe": "RPE 7.5-8.5"},
    "emagrecimento": {"series_comp": 3, "series_iso": 3, "reps_comp": "12-15", "reps_iso": "15", "rest_comp": 45, "rest_iso": 40, "rpe": "RPE 7-8"},
    "condicionamento": {"series_comp": 3, "series_iso": 2, "reps_comp": "12-16", "reps_iso": "15-20", "rest_comp": 40, "rest_iso": 30, "rpe": "RPE 7-8"},
    "mobilidade": {"series_comp": 2, "series_iso": 2, "reps_comp": "10-12", "reps_iso": "30-40s", "rest_comp": 35, "rest_iso": 30, "rpe": "RPE 5-6"},
}


def calcular_imc(peso_kg: float, altura_cm: float) -> tuple[float, str]:
    altura_m = altura_cm / 100.0
    imc = round(peso_kg / (altura_m * altura_m), 1)
    if imc < 18.5:
        cls = "Abaixo do peso"
    elif imc < 25.0:
        cls = "Peso adequado"
    elif imc < 30.0:
        cls = "Sobrepeso"
    elif imc < 35.0:
        cls = "Obesidade grau I"
    elif imc < 40.0:
        cls = "Obesidade grau II"
    else:
        cls = "Obesidade grau III"
    return imc, cls


def estimar_faixa_calorica(req: TreinoRequest) -> str:
    # Fórmula Mifflin-St Jeor simplificada + multiplicador de atividade
    base = (10 * req.peso_kg) + (6.25 * req.altura_cm) - (5 * req.idade)
    if req.sexo == "M":
        tmb = base + 5
    elif req.sexo == "F":
        tmb = base - 161
    else:
        tmb = base - 78

    fator = 1.35 + min(req.dias_semana, 6) * 0.06
    gasto = tmb * fator

    if req.objetivo == "emagrecimento":
        low, high = int(gasto - 450), int(gasto - 250)
        return f"{low:,}–{high:,} kcal/dia (déficit moderado)".replace(",", ".")
    if req.objetivo == "hipertrofia":
        low, high = int(gasto + 200), int(gasto + 380)
        return f"{low:,}–{high:,} kcal/dia (superávit controlado)".replace(",", ".")
    low, high = int(gasto - 100), int(gasto + 150)
    return f"{low:,}–{high:,} kcal/dia (manutenção)".replace(",", ".")


def detectar_restricoes(req: TreinoRequest) -> tuple[set[str], list[str], set[str]]:
    texto = " ".join([req.descricao_livre, *req.lesoes_limitacoes]).lower()
    restricoes: set[str] = set()
    alertas: list[str] = []

    for item in req.lesoes_limitacoes:
        clean = item.strip().lower()
        if clean in INJURY_KEYWORDS:
            restricoes.add(clean)

    for tag, keywords in INJURY_KEYWORDS.items():
        if any(kw in texto for kw in keywords):
            restricoes.add(tag)

    for tag in sorted(restricoes):
        if tag in INJURY_TIPS:
            alertas.append(f"Adaptação ({tag}): {INJURY_TIPS[tag]}")

    if any(k in texto for k in ("pouco tempo", "rápido", "rapido", "corrido")):
        alertas.append("Ritmo otimizado: priorizamos exercícios compostos e descansos objetivos para caber na sua rotina.")

    equipamentos_efetivos = set(req.equipamentos or ["peso_corporal"])
    if any(k in texto for k in ("sem equipamento", "em casa", "só peso do corpo", "so peso do corpo")):
        if not equipamentos_efetivos.intersection({"elasticos", "halteres", "kettlebell"}):
            equipamentos_efetivos = {"peso_corporal"}
        alertas.append("Treino domiciliar: exercícios filtrados para o que funciona em espaço reduzido.")

    if not req.equipamentos:
        equipamentos_efetivos = {"peso_corporal"}
        alertas.append("Nenhum equipamento informado: plano montado com peso corporal.")

    return restricoes, alertas, equipamentos_efetivos


def _selecionar_divisao(req: TreinoRequest) -> tuple[str, list[tuple[str, str, list[str]]]]:
    if req.objetivo == "mobilidade":
        slots = [
            ("Dia A", "Mobilidade & Core Estável", ["mobilidade", "core", "gluteos", "costas"]),
            ("Dia B", "Fluxo Articular & Cadeia Posterior", ["mobilidade", "posterior", "ombros", "core"]),
            ("Dia C", "Postura, Quadril & Cardio Leve", ["mobilidade", "quadriceps", "costas", "cardio"]),
        ]
        return "Mobilidade & Estabilidade", slots[: req.dias_semana]

    d = req.dias_semana
    if d == 2:
        return "Full Body A/B", [
            ("Dia A", "Full Body — Empurrar & Quadríceps", ["quadriceps", "peito", "costas", "ombros", "core"]),
            ("Dia B", "Full Body — Puxar & Posterior", ["posterior", "gluteos", "costas", "peito", "core"]),
        ]
    if d == 3:
        if req.nivel == "iniciante":
            return "Full Body (3x/semana)", [
                ("Dia A", "Corpo Inteiro — Base", ["quadriceps", "peito", "costas", "core"]),
                ("Dia B", "Corpo Inteiro — Posterior & Postura", ["posterior", "gluteos", "ombros", "costas", "core"]),
                ("Dia C", "Corpo Inteiro — Metabólico", ["quadriceps", "peito", "costas", "biceps", "triceps", "cardio"]),
            ]
        return "ABC — Push / Pull / Legs", [
            ("Dia A", "Push — Peito, Ombros & Tríceps", ["peito", "ombros", "triceps", "core"]),
            ("Dia B", "Pull — Costas, Posteriores de Ombro & Bíceps", ["costas", "ombros", "biceps", "core"]),
            ("Dia C", "Legs — Quadríceps, Posterior & Glúteos", ["quadriceps", "posterior", "gluteos", "core"]),
        ]
    if d == 4:
        return "Upper / Lower (ABxAB)", [
            ("Dia A", "Upper 1 — Peito, Costas & Ombros", ["peito", "costas", "ombros", "triceps"]),
            ("Dia B", "Lower 1 — Quadríceps & Core", ["quadriceps", "gluteos", "posterior", "core"]),
            ("Dia C", "Upper 2 — Costas, Peito & Braços", ["costas", "peito", "biceps", "triceps", "ombros"]),
            ("Dia D", "Lower 2 — Posterior, Glúteos & Core", ["posterior", "gluteos", "quadriceps", "core"]),
        ]
    if d == 5:
        return "Upper / Lower + Push / Pull / Legs", [
            ("Dia A", "Upper — Força & Estabilidade", ["peito", "costas", "ombros", "triceps"]),
            ("Dia B", "Lower — Quadríceps & Glúteos", ["quadriceps", "gluteos", "posterior", "core"]),
            ("Dia C", "Push — Peito, Ombro & Tríceps", ["peito", "ombros", "triceps", "core"]),
            ("Dia D", "Pull — Costas & Bíceps", ["costas", "ombros", "biceps", "core"]),
            ("Dia E", "Legs & Condicionamento", ["posterior", "gluteos", "quadriceps", "cardio"]),
        ]
    return "Push / Pull / Legs (2x)", [
        ("Dia A", "Push 1 — Força de Empurrar", ["peito", "ombros", "triceps"]),
        ("Dia B", "Pull 1 — Força de Puxar", ["costas", "ombros", "biceps"]),
        ("Dia C", "Legs 1 — Foco Quadríceps", ["quadriceps", "gluteos", "core"]),
        ("Dia D", "Push 2 — Volume & Definição", ["peito", "ombros", "triceps", "core"]),
        ("Dia E", "Pull 2 — Costas & Postura", ["costas", "biceps", "mobilidade"]),
        ("Dia F", "Legs 2 — Posterior & Cardio", ["posterior", "gluteos", "cardio", "core"]),
    ]


def _pick_exercises(
    grupo: str,
    equipamentos: set[str],
    nivel: str,
    restricoes: set[str],
    usados: set[str],
    limit: int = 2,
) -> list[tuple[ExerciseDef, str | None]]:
    nivel_max = LEVEL_RANK[nivel]
    candidatos = [
        ex for ex in EXERCICIOS
        if ex.grupo == grupo
        and ex.equipamento in equipamentos
        and LEVEL_RANK[ex.nivel_min] <= nivel_max
        and not restricoes.intersection(ex.contra_indicacoes)
    ]

    # Se não houver candidato seguro com o equipamento exato, cai para peso corporal seguro
    adaptacao_note: str | None = None
    if not candidatos:
        candidatos = [
            ex for ex in EXERCICIOS
            if ex.grupo == grupo
            and not restricoes.intersection(ex.contra_indicacoes)
        ]
        if candidatos:
            adaptacao_note = "Adaptado para manter segurança articular/disponibilidade"

    # Ainda vazio? Prioriza core/mobilidade seguro
    if not candidatos:
        return []

    # Prioriza exercícios ainda não usados na semana e compostos primeiro
    candidatos.sort(
        key=lambda ex: (
            ex.nome in usados,
            ex.padrao != "composto",
            ex.equipamento == "peso_corporal" and len(equipamentos) > 1,
        )
    )

    escolhidos: list[tuple[ExerciseDef, str | None]] = []
    for ex in candidatos[:limit]:
        note = adaptacao_note
        if restricoes and not note and ex.contra_indicacoes:
            note = "Seguro dentro das restrições informadas"
        escolhidos.append((ex, note))
        usados.add(ex.nome)
    return escolhidos


def _build_markdown(plan_dict: dict) -> str:
    lines = [
        f"# Plano de Treino — {plan_dict['nome']}",
        "",
        f"- **Objetivo:** {plan_dict['objetivo'].capitalize()} | **Nível:** {plan_dict['nivel'].capitalize()}",
        f"- **Divisão:** {plan_dict['divisao_nome']} ({plan_dict['dias_semana']}x/semana • ~{plan_dict['duracao_minutos']} min)",
        f"- **IMC:** {plan_dict['imc']} ({plan_dict['classificacao_imc']})",
        f"- **Estimativa calórica:** {plan_dict['faixa_calorica_estimada']}",
        "",
    ]
    if plan_dict["alertas_adaptacao"]:
        lines.append("## Adaptações aplicadas")
        for alerta in plan_dict["alertas_adaptacao"]:
            lines.append(f"- {alerta}")
        lines.append("")

    for dia in plan_dict["dias"]:
        lines.append(f"## {dia.dia_label} — {dia.titulo}")
        lines.append(f"*Aquecimento:* {dia.aquecimento}")
        lines.append("")
        lines.append("| Exercício | Grupo | Séries | Reps | Descanso | RPE |")
        lines.append("| --- | --- | :---: | :---: | :---: | :---: |")
        for ex in dia.exercicios:
            lines.append(
                f"| {ex.nome} | {ex.grupo_muscular} | {ex.series} | {ex.repeticoes} | {ex.descanso_seg}s | {ex.rpe} |"
            )
        lines.append("")
        lines.append(f"*Finalização:* {dia.finalizacao}")
        lines.append("")

    lines.append("> Aviso: plano gerado automaticamente para fins educacionais. Consulte um profissional de educação física antes de iniciar treinos intensos.")
    return "\n".join(lines)


def _format_exercicio(ex: ExerciseDef, preset: dict, adaptacao: str | None) -> ExercicioOut:
    is_comp = ex.padrao == "composto"
    return ExercicioOut(
        nome=ex.nome,
        grupo_muscular=ex.grupo,
        equipamento=ex.equipamento.replace("_", " "),
        series=preset["series_comp"] if is_comp else preset["series_iso"],
        repeticoes=preset["reps_comp"] if is_comp else preset["reps_iso"],
        descanso_seg=preset["rest_comp"] if is_comp else preset["rest_iso"],
        rpe=preset["rpe"],
        dica_execucao=ex.dica,
        adaptacao=adaptacao,
    )


def _max_exercicios_por_dia(duracao_min: int, nivel: str) -> int:
    if duracao_min <= 30:
        return 4
    if duracao_min <= 45:
        return 5
    if duracao_min <= 65:
        return 6 if nivel != "avancado" else 7
    return 7


def _maybe_llm_note() -> str | None:
    """
    Gancho opcional para enriquecimento via LLM quando o usuário configurar
    OPENAI_API_KEY ou ANTHROPIC_API_KEY no ambiente.
    Sem chave configurada, permanece 100% determinístico e sem chamadas externas.
    """
    if os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"):
        return (
            "Chave de LLM detectada no ambiente: o motor determinístico manteve "
            "as regras de segurança e estrutura como base confiável."
        )
    return None


def gerar_plano(req: TreinoRequest) -> TreinoPlanOut:
    imc, cls_imc = calcular_imc(req.peso_kg, req.altura_cm)
    calorias = estimar_faixa_calorica(req)
    restricoes, alertas, equipamentos = detectar_restricoes(req)
    divisao_nome, slots = _selecionar_divisao(req)
    preset = OBJECTIVE_PRESETS[req.objetivo]
    max_ex = _max_exercicios_por_dia(req.duracao_minutos, req.nivel)

    llm_note = _maybe_llm_note()
    if llm_note:
        alertas.append(llm_note)

    usados_semana: set[str] = set()
    dias: list[DiaTreinoOut] = []

    for idx, (dia_label, titulo, grupos) in enumerate(slots, start=1):
        exercicios_dia: list[ExercicioOut] = []
        # 1ª passada: 1 exercício por grupo
        for g in grupos:
            if len(exercicios_dia) >= max_ex:
                break
            picks = _pick_exercises(g, equipamentos, req.nivel, restricoes, usados_semana, limit=1)
            for ex, note in picks:
                exercicios_dia.append(_format_exercicio(ex, preset, note))

        # 2ª passada: completa até max_ex nos grupos principais
        if len(exercicios_dia) < max_ex:
            for g in grupos:
                if len(exercicios_dia) >= max_ex:
                    break
                picks = _pick_exercises(g, equipamentos, req.nivel, restricoes, usados_semana, limit=1)
                for ex, note in picks:
                    if not any(e.nome == ex.nome for e in exercicios_dia):
                        exercicios_dia.append(_format_exercicio(ex, preset, note))

        if req.objetivo in ("emagrecimento", "condicionamento") and len(exercicios_dia) < max_ex + 1:
            cardio_picks = _pick_exercises("cardio", equipamentos, req.nivel, restricoes, set(), limit=1)
            for ex, note in cardio_picks:
                if not any(e.nome == ex.nome for e in exercicios_dia):
                    exercicios_dia.append(
                        ExercicioOut(
                            nome=ex.nome,
                            grupo_muscular="cardio",
                            equipamento=ex.equipamento.replace("_", " "),
                            series=1,
                            repeticoes="10-15 min" if req.duracao_minutos >= 45 else "8-10 min",
                            descanso_seg=0,
                            rpe="Moderado (RPE 6-7)",
                            dica_execucao=ex.dica,
                            adaptacao=note,
                        )
                    )

        aquecimento = (
            "5 min de mobilidade articular (ombros, torácica e quadril) + 1 série leve no 1º exercício."
        )
        finalizacao = (
            "5 min de volta à calma com respiração diafragmática e alongamento leve dos grupos treinados."
        )
        if req.objetivo == "emagrecimento":
            finalizacao = "Mantenha hidratação e finalize com 5 min de caminhada leve para desacelerar os batimentos."

        dias.append(
            DiaTreinoOut(
                id=f"dia-{idx}",
                dia_label=dia_label,
                titulo=titulo,
                foco=", ".join(dict.fromkeys(grupos)).replace("quadriceps", "quadríceps").replace("gluteos", "glúteos"),
                duracao_estimada_min=min(req.duracao_minutos, max(25, len(exercicios_dia) * 8 + 8)),
                aquecimento=aquecimento,
                exercicios=exercicios_dia,
                finalizacao=finalizacao,
            )
        )

    resumo = (
        f"Plano {divisao_nome} montado para {req.nome} com foco em {req.objetivo} "
        f"(nível {req.nivel}, {req.dias_semana}x/semana, ~{req.duracao_minutos} min/sessão). "
        f"Progressão sugerida: ao completar o topo da faixa de repetições com boa técnica, aumente a carga em 2–5%."
    )

    payload = {
        "gerado_em": datetime.now(UTC).isoformat(),
        "modo_geracao": "deterministico",
        "nome": req.nome,
        "imc": imc,
        "classificacao_imc": cls_imc,
        "faixa_calorica_estimada": calorias,
        "objetivo": req.objetivo,
        "nivel": req.nivel,
        "dias_semana": req.dias_semana,
        "duracao_minutos": req.duracao_minutos,
        "divisao_nome": divisao_nome,
        "resumo": resumo,
        "alertas_adaptacao": alertas,
        "dias": dias,
    }
    payload["markdown"] = _build_markdown(payload)
    return TreinoPlanOut(**payload)


def grupos_disponiveis(exercicios: Iterable[ExerciseDef] = EXERCICIOS) -> list[str]:
    return sorted({e.grupo for e in exercicios})
