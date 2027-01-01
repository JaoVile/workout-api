from dataclasses import dataclass

from workout_api.treinos.schemas import OpcaoLabel, PerfilDemoOut, TreinoRequest


@dataclass(frozen=True)
class ExerciseDef:
    nome: str
    grupo: str
    equipamento: str
    nivel_min: str
    padrao: str  # "composto" | "isolado"
    contra_indicacoes: tuple[str, ...]
    dica: str


OBJETIVOS: list[OpcaoLabel] = [
    OpcaoLabel(id="hipertrofia", label="Hipertrofia", descricao="Ganho de massa muscular e simetria"),
    OpcaoLabel(id="emagrecimento", label="Emagrecimento", descricao="Definição com alto gasto calórico"),
    OpcaoLabel(id="forca", label="Força", descricao="Progressão de carga em movimentos base"),
    OpcaoLabel(id="condicionamento", label="Condicionamento", descricao="Resistência muscular e cardiovascular"),
    OpcaoLabel(id="mobilidade", label="Mobilidade", descricao="Estabilidade articular e controle motor"),
]

NIVEIS: list[OpcaoLabel] = [
    OpcaoLabel(id="iniciante", label="Iniciante", descricao="0 a 6 meses de prática consistente"),
    OpcaoLabel(id="intermediario", label="Intermediário", descricao="6 meses a 2 anos de treino"),
    OpcaoLabel(id="avancado", label="Avançado", descricao="Mais de 2 anos com boa técnica"),
]

EQUIPAMENTOS: list[OpcaoLabel] = [
    OpcaoLabel(id="peso_corporal", label="Peso corporal", descricao="Sem equipamento necessário"),
    OpcaoLabel(id="halteres", label="Halteres", descricao="Pares de halteres / banco"),
    OpcaoLabel(id="barra", label="Barra e anilhas", descricao="Barra olímpica ou fixa"),
    OpcaoLabel(id="maquinas", label="Máquinas", descricao="Estações guiadas de academia"),
    OpcaoLabel(id="cabos", label="Cabos / Polias", descricao="Cross-over e polia baixa/alta"),
    OpcaoLabel(id="elasticos", label="Elásticos", descricao="Mini-bands ou super-bands"),
    OpcaoLabel(id="kettlebell", label="Kettlebell", descricao="Treinos balísticos e funcionais"),
    OpcaoLabel(id="cardio", label="Cardio", descricao="Esteira, bike, remo ou escada"),
]

LESOES_COMUNS: list[str] = [
    "joelho",
    "lombar",
    "ombro",
    "punho",
    "cotovelo",
    "tornozelo",
]

EXERCICIOS: tuple[ExerciseDef, ...] = (
    # PEITO
    ExerciseDef(
        "Supino reto com barra", "peito", "barra", "intermediario", "composto",
        ("ombro", "punho"), "Escápulas retraídas e pés firmes no chão durante toda a série.",
    ),
    ExerciseDef(
        "Supino reto com halteres", "peito", "halteres", "iniciante", "composto",
        ("ombro",), "Desça os halteres até a linha do peito mantendo cotovelos a ~45°.",
    ),
    ExerciseDef(
        "Supino inclinado com halteres", "peito", "halteres", "iniciante", "composto",
        ("ombro",), "Banco a 30° enfatiza o peitoral superior sem sobrecarregar o deltoide.",
    ),
    ExerciseDef(
        "Supino na máquina", "peito", "maquinas", "iniciante", "composto",
        (), "Excelente estabilidade para manter tensão constante no peitoral.",
    ),
    ExerciseDef(
        "Crucifixo no cabo", "peito", "cabos", "iniciante", "isolado",
        ("ombro",), "Mantenha leve flexão nos cotovelos e segure 1s no pico da contração.",
    ),
    ExerciseDef(
        "Flexão de braços", "peito", "peso_corporal", "iniciante", "composto",
        ("punho",), "Corpo alinhado da cabeça aos calcanhares; use joelhos apoiados se precisar.",
    ),
    ExerciseDef(
        "Flexão inclinada em apoio elevado", "peito", "peso_corporal", "iniciante", "composto",
        (), "Reduz a carga no punho e no ombro; ótima progressão de controle.",
    ),
    ExerciseDef(
        "Supino com elástico em pé", "peito", "elasticos", "iniciante", "composto",
        (), "Ancore o elástico atrás do tronco e empurre controlando a volta.",
    ),

    # COSTAS
    ExerciseDef(
        "Puxada frontal na polia", "costas", "cabos", "iniciante", "composto",
        (), "Puxe o cotovelo em direção ao quadril sem inclinar excessivamente o tronco.",
    ),
    ExerciseDef(
        "Remada baixa no cabo", "costas", "cabos", "iniciante", "composto",
        (), "Peito aberto e pausa de 1s aproximando as escápulas no final.",
    ),
    ExerciseDef(
        "Remada apoiada na máquina", "costas", "maquinas", "iniciante", "composto",
        (), "O apoio torácico protege a lombar e isola melhor o dorso.",
    ),
    ExerciseDef(
        "Remada unilateral com halter", "costas", "halteres", "iniciante", "composto",
        ("lombar",), "Apoie bem mão e joelho no banco para neutralizar a coluna.",
    ),
    ExerciseDef(
        "Remada curvada com barra", "costas", "barra", "intermediario", "composto",
        ("lombar",), "Coluna neutra e abdômen firme; evite usar impulso do quadril.",
    ),
    ExerciseDef(
        "Barra fixa / graviton", "costas", "barra", "intermediario", "composto",
        ("ombro", "cotovelo"), "Inicie o movimento deprimindo as escápulas antes de flexionar o braço.",
    ),
    ExerciseDef(
        "Remada com elástico sentado", "costas", "elasticos", "iniciante", "composto",
        (), "Passe o elástico nos pés e puxe firme mantendo os ombros longe das orelhas.",
    ),
    ExerciseDef(
        "Superman isométrico no solo", "costas", "peso_corporal", "iniciante", "isolado",
        ("lombar",), "Eleve tronco e pernas suavemente sem hiperestender o pescoço.",
    ),
    ExerciseDef(
        "Remada invertida na barra/mesa", "costas", "peso_corporal", "iniciante", "composto",
        (), "Ótima alternativa de puxada usando apenas o peso corporal.",
    ),
    ExerciseDef(
        "Remada renegada com kettlebell", "costas", "kettlebell", "intermediario", "composto",
        ("punho", "lombar"), "Mantenha o quadril parado durante cada puxada unilateral.",
    ),

    # OMBROS
    ExerciseDef(
        "Desenvolvimento com halteres", "ombros", "halteres", "iniciante", "composto",
        ("ombro", "lombar"), "Evite arquear a lombar; empurre os halteres no plano da escápula.",
    ),
    ExerciseDef(
        "Desenvolvimento na máquina", "ombros", "maquinas", "iniciante", "composto",
        ("ombro",), "Trajetória guiada para maior segurança articular.",
    ),
    ExerciseDef(
        "Elevação lateral com halteres", "ombros", "halteres", "iniciante", "isolado",
        (), "Eleve até a altura dos ombros com controle excêntrico de 2 segundos.",
    ),
    ExerciseDef(
        "Face pull na polia", "ombros", "cabos", "iniciante", "isolado",
        (), "Fortalece deltoide posterior e manguito rotador; excelente para saúde articular.",
    ),
    ExerciseDef(
        "Crucifixo inverso na máquina", "ombros", "maquinas", "iniciante", "isolado",
        (), "Ótimo para postura e estabilidade escapular sem estresse na lombar.",
    ),
    ExerciseDef(
        "Elevação lateral com elástico", "ombros", "elasticos", "iniciante", "isolado",
        (), "Tensão progressiva do início ao fim da amplitude.",
    ),
    ExerciseDef(
        "Y-T-W escapular no solo", "ombros", "peso_corporal", "iniciante", "isolado",
        (), "Ativa trapézio inferior e melhora a estabilidade do ombro sem carga.",
    ),
    ExerciseDef(
        "Press militar com kettlebell", "ombros", "kettlebell", "intermediario", "composto",
        ("ombro",), "Punho neutro e abdômen travado durante toda a subida.",
    ),

    # BÍCEPS
    ExerciseDef(
        "Rosca direta com halteres", "biceps", "halteres", "iniciante", "isolado",
        ("cotovelo",), "Cotovelos estáveis ao lado do corpo; suba sem balançar o tronco.",
    ),
    ExerciseDef(
        "Rosca martelo com halteres", "biceps", "halteres", "iniciante", "isolado",
        (), "Pegada neutra reduz a tensão no punho e trabalha braquiorradial.",
    ),
    ExerciseDef(
        "Rosca direta na barra", "biceps", "barra", "iniciante", "isolado",
        ("punho", "cotovelo"), "Evite estender o punho na subida; use amplitude completa.",
    ),
    ExerciseDef(
        "Rosca no cabo com corda", "biceps", "cabos", "iniciante", "isolado",
        (), "Tensão contínua em toda a amplitude do movimento.",
    ),
    ExerciseDef(
        "Rosca com elástico", "biceps", "elasticos", "iniciante", "isolado",
        (), "Pise no elástico com postura ereta e controle bem a descida.",
    ),

    # TRÍCEPS
    ExerciseDef(
        "Tríceps corda na polia", "triceps", "cabos", "iniciante", "isolado",
        (), "Abra levemente a corda no final da extensão mantendo ombros parados.",
    ),
    ExerciseDef(
        "Tríceps testa com halteres", "triceps", "halteres", "intermediario", "isolado",
        ("cotovelo",), "Desça os halteres ao lado da cabeça com total controle.",
    ),
    ExerciseDef(
        "Tríceps banco (mergulho)", "triceps", "peso_corporal", "iniciante", "composto",
        ("ombro", "punho"), "Desça apenas até ~90° nos cotovelos para poupar os ombros.",
    ),
    ExerciseDef(
        "Extensão de tríceps com elástico", "triceps", "elasticos", "iniciante", "isolado",
        (), "Simula o tríceps polia em casa com excelente segurança.",
    ),
    ExerciseDef(
        "Tríceps máquina", "triceps", "maquinas", "iniciante", "isolado",
        (), "Apoio dorsal garante foco total na extensão do cotovelo.",
    ),

    # QUADRÍCEPS
    ExerciseDef(
        "Agachamento livre com barra", "quadriceps", "barra", "intermediario", "composto",
        ("joelho", "lombar"), "Joelhos acompanhando a ponta dos pés e peito aberto.",
    ),
    ExerciseDef(
        "Agachamento goblet com halter", "quadriceps", "halteres", "iniciante", "composto",
        ("joelho",), "Peso à frente ajuda a manter o tronco mais ereto e seguro.",
    ),
    ExerciseDef(
        "Agachamento goblet com kettlebell", "quadriceps", "kettlebell", "iniciante", "composto",
        ("joelho",), "Segure o kettlebell próximo ao peito e controle 3s na descida.",
    ),
    ExerciseDef(
        "Leg press 45°", "quadriceps", "maquinas", "iniciante", "composto",
        ("joelho",), "Não trave os joelhos no topo e mantenha a lombar apoiada no banco.",
    ),
    ExerciseDef(
        "Cadeira extensora (amplitude controlada)", "quadriceps", "maquinas", "iniciante", "isolado",
        (), "Amplitude confortável sem dor; segure 1s no topo da contração.",
    ),
    ExerciseDef(
        "Agachamento peso corporal", "quadriceps", "peso_corporal", "iniciante", "composto",
        (), "Desça até onde mantém a coluna neutra e o calcanhar firme no solo.",
    ),
    ExerciseDef(
        "Agachamento isométrico na parede (wall sit)", "quadriceps", "peso_corporal", "iniciante", "isolado",
        (), "Excelente para fortalecer quadríceps com baixo estresse articular no joelho.",
    ),
    ExerciseDef(
        "Afundo alternado", "quadriceps", "peso_corporal", "intermediario", "composto",
        ("joelho", "tornozelo"), "Passo firme e tronco levemente inclinado para frente.",
    ),

    # POSTERIOR & GLÚTEOS
    ExerciseDef(
        "Levantamento terra romeno (RDL) com halteres", "posterior", "halteres", "iniciante", "composto",
        ("lombar",), "Empurre o quadril para trás mantendo os halteres próximos às pernas.",
    ),
    ExerciseDef(
        "Stiff com barra", "posterior", "barra", "intermediario", "composto",
        ("lombar",), "Coluna estritamente neutra; sinta o alongamento no posterior.",
    ),
    ExerciseDef(
        "Mesa flexora", "posterior", "maquinas", "iniciante", "isolado",
        (), "Ótimo isolador de posteriores sem sobrecarregar a lombar.",
    ),
    ExerciseDef(
        "Ponte de glúteo no solo", "gluteos", "peso_corporal", "iniciante", "composto",
        (), "Contraia os glúteos por 2s no topo sem arquear excessivamente a lombar.",
    ),
    ExerciseDef(
        "Elevação pélvica com barra", "gluteos", "barra", "intermediario", "composto",
        (), "Queixo levemente recolhido e foco na extensão completa do quadril.",
    ),
    ExerciseDef(
        "Elevação pélvica na máquina", "gluteos", "maquinas", "iniciante", "composto",
        (), "Excelente estabilidade e sobrecarga progressiva para glúteos.",
    ),
    ExerciseDef(
        "Abdução de quadril com elástico", "gluteos", "elasticos", "iniciante", "isolado",
        (), "Trabalha glúteo médio, essencial para proteger joelhos e quadril.",
    ),
    ExerciseDef(
        "Kettlebell swing", "posterior", "kettlebell", "intermediario", "composto",
        ("lombar", "ombro"), "Movimento vem da explosão do quadril, nunca dos braços.",
    ),
    ExerciseDef(
        "Good morning com elástico", "posterior", "elasticos", "iniciante", "composto",
        (), "Padrão de dobradiça de quadril com baixa carga axial.",
    ),

    # CORE
    ExerciseDef(
        "Prancha frontal", "core", "peso_corporal", "iniciante", "isolado",
        (), "Contraia glúteos e abdômen; não deixe o quadril cair.",
    ),
    ExerciseDef(
        "Dead bug controlado", "core", "peso_corporal", "iniciante", "isolado",
        (), "Lombar colada no chão o tempo todo; excelente para estabilidade profunda.",
    ),
    ExerciseDef(
        "Bird-dog (perdigueiro)", "core", "peso_corporal", "iniciante", "isolado",
        (), "Padrão ouro para estabilidade lombar e coordenação contra-lateral.",
    ),
    ExerciseDef(
        "Pallof press no cabo", "core", "cabos", "iniciante", "isolado",
        (), "Antirrotação limpa que protege a coluna e ativa o core inteiro.",
    ),
    ExerciseDef(
        "Prancha lateral", "core", "peso_corporal", "iniciante", "isolado",
        ("ombro",), "Fortalece oblíquos e quadrado lombar com baixo estresse.",
    ),

    # CARDIO & MOBILIDADE
    ExerciseDef(
        "Caminhada inclinada na esteira", "cardio", "cardio", "iniciante", "composto",
        (), "Alto gasto calórico com baixíssimo impacto articular.",
    ),
    ExerciseDef(
        "Bicicleta ergométrica intervalada", "cardio", "cardio", "iniciante", "composto",
        (), "Ótima opção cardiovascular segura para joelhos e tornozelos.",
    ),
    ExerciseDef(
        "Polichinelo adaptado (sem salto)", "cardio", "peso_corporal", "iniciante", "composto",
        (), "Eleva a frequência cardíaca mantendo impacto zero.",
    ),
    ExerciseDef(
        "Jumping jack (polichinelo)", "cardio", "peso_corporal", "iniciante", "composto",
        ("joelho", "tornozelo", "impacto"), "Mantenha ritmo contínuo e aterrissagem suave.",
    ),
    ExerciseDef(
        "Burpee adaptado", "cardio", "peso_corporal", "intermediario", "composto",
        ("joelho", "lombar", "punho", "impacto"), "Faça passo a passo se sentir fadiga ou desconforto.",
    ),
    ExerciseDef(
        "Mobilidade torácica (cat-cow + rotação)", "mobilidade", "peso_corporal", "iniciante", "isolado",
        (), "Inspire abrindo o peito, expire arredondando suavemente as costas.",
    ),
    ExerciseDef(
        "Mobilidade de quadril 90/90", "mobilidade", "peso_corporal", "iniciante", "isolado",
        (), "Troque os lados devagar buscando amplitude confortável sem forçar o joelho.",
    ),
    ExerciseDef(
        "Alongamento ativo de cadeia posterior", "mobilidade", "elasticos", "iniciante", "isolado",
        (), "Segure 20–30s com respiração lenta e sem tensionar os ombros.",
    ),
)

PERFIS_DEMO: list[PerfilDemoOut] = [
    PerfilDemoOut(
        id="hipertrofia-academia",
        titulo="Hipertrofia (4 dias)",
        subtitulo="Intermediário • Academia completa",
        payload=TreinoRequest(
            nome="Lucas Andrade",
            idade=26,
            sexo="M",
            peso_kg=78.0,
            altura_cm=178.0,
            objetivo="hipertrofia",
            nivel="intermediario",
            dias_semana=4,
            duracao_minutos=60,
            equipamentos=["peso_corporal", "halteres", "barra", "maquinas", "cabos"],
            lesoes_limitacoes=[],
            descricao_livre="Quero ganhar massa muscular com foco em peito, costas e postura, treinando antes do trabalho.",
        ),
    ),
    PerfilDemoOut(
        id="iniciante-casa",
        titulo="Iniciante em casa",
        subtitulo="3 dias • Peso corporal + elásticos",
        payload=TreinoRequest(
            nome="Camila Souza",
            idade=29,
            sexo="F",
            peso_kg=64.0,
            altura_cm=165.0,
            objetivo="condicionamento",
            nivel="iniciante",
            dias_semana=3,
            duracao_minutos=35,
            equipamentos=["peso_corporal", "elasticos"],
            lesoes_limitacoes=[],
            descricao_livre="Treino rápido em casa, pouco tempo na semana, quero retomar o ritmo e melhorar disposição.",
        ),
    ),
    PerfilDemoOut(
        id="emagrecimento-joelho",
        titulo="Emagrecimento seguro",
        subtitulo="Restrição no joelho • Baixo impacto",
        payload=TreinoRequest(
            nome="Rafael Costa",
            idade=34,
            sexo="M",
            peso_kg=94.0,
            altura_cm=175.0,
            objetivo="emagrecimento",
            nivel="iniciante",
            dias_semana=4,
            duracao_minutos=45,
            equipamentos=["peso_corporal", "halteres", "maquinas", "cabos", "cardio"],
            lesoes_limitacoes=["joelho"],
            descricao_livre="Tenho desconforto no joelho direito em agachamentos fundos e saltos. Quero emagrecer com segurança.",
        ),
    ),
    PerfilDemoOut(
        id="forca-mobilidade",
        titulo="Força & Mobilidade",
        subtitulo="5 dias • Halteres, barra e kettlebell",
        payload=TreinoRequest(
            nome="Beatriz Lima",
            idade=31,
            sexo="F",
            peso_kg=62.0,
            altura_cm=168.0,
            objetivo="forca",
            nivel="avancado",
            dias_semana=5,
            duracao_minutos=65,
            equipamentos=["peso_corporal", "halteres", "barra", "kettlebell"],
            lesoes_limitacoes=["lombar"],
            descricao_livre="Busco aumentar força geral protegendo a lombar e manter mobilidade torácica.",
        ),
    ),
]
