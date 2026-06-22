# Configurações centrais do jogo (tela, cores, regras e caminhos de arquivos).
LARGURA_TELA = 1280
ALTURA_TELA = 720
FPS = 60

TITULO_JOGO = "Drift Invaders: The Pipeline Defense"

# Cores gerais da interface.
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA = (212, 212, 212)
COR_FUNDO = (10, 14, 30)
COR_FUNDO_TOPO = (7, 11, 26)
COR_FUNDO_BASE = (26, 15, 46)
COR_JOGADOR = (0, 225, 255)
COR_JOGADOR_2 = (255, 92, 190)
CORES_JOGADORES = {1: COR_JOGADOR, 2: COR_JOGADOR_2}
COR_TIRO = (140, 255, 215)
COR_ZONA_CRITICA = (255, 70, 85)
COR_TEXTO = (228, 236, 250)
COR_TEXTO_SUAVE = (148, 168, 205)
COR_DESTAQUE = (255, 208, 84)
COR_VITORIA = (110, 235, 140)

# Regras gerais da partida.
VIDAS_INICIAIS = 3
VELOCIDADE_JOGADOR = 11
COOLDOWN_TIRO = 14  # Quadros de espera entre um disparo e outro (~0,23 s a 60 FPS).
TOTAL_ONDAS = 5
DURACAO_PREPARACAO_ONDA = 120  # 2 segundos seguros antes de cada onda.
DURACAO_AVISO_SPAWN = 36  # Marcador aparece 0,6 s antes do invasor.
DURACAO_INVULNERABILIDADE = 90  # 1,5 s de proteção após perder vida.
LIMIAR_PERIGO = 0.68  # Invasores abaixo desta proporção recebem alerta.

# A campanha usa os mesmos tipos de inimigos em todas as dificuldades; somente
# números simples são ajustados. O modo difícil preserva o balanceamento antigo.
DIFICULDADES = {
    "facil": {
        "nome": "FÁCIL",
        "descricao": "Mais vidas, alvos generosos e ritmo tranquilo",
        "vidas": 5,
        "quantidades": [6, 8, 10, 12, 14],
        "intervalos": [85, 75, 65, 58, 52],
        "velocidades_extras": [0.0, 0.1, 0.2, 0.3, 0.4],
        "multiplicador_velocidade": 0.85,
        "cooldown_tiro": 12,
        "largura_tiro": 9,
        "margem_acerto": 5,
    },
    "normal": {
        "nome": "NORMAL",
        "descricao": "Progressão equilibrada para a primeira campanha",
        "vidas": 4,
        "quantidades": [7, 9, 11, 13, 15],
        "intervalos": [70, 62, 54, 48, 42],
        "velocidades_extras": [0.0, 0.15, 0.3, 0.45, 0.6],
        "multiplicador_velocidade": 1.0,
        "cooldown_tiro": 14,
        "largura_tiro": 8,
        "margem_acerto": 3,
    },
    "dificil": {
        "nome": "DIFÍCIL",
        "descricao": "Ritmo original rápido e precisão máxima",
        "vidas": 3,
        "quantidades": [8, 10, 12, 14, 16],
        "intervalos": [55, 48, 42, 36, 30],
        "velocidades_extras": [0.0, 0.3, 0.6, 0.9, 1.2],
        "multiplicador_velocidade": 1.0,
        "cooldown_tiro": 14,
        "largura_tiro": 5,
        "margem_acerto": 0,
    },
}

MULTIPLICADOR_VELOCIDADE_ASSISTENCIA = 0.85
VIDAS_EXTRAS_ASSISTENCIA = 1
DERROTAS_PARA_OFERECER_ASSISTENCIA = 2

# Bônus "Retraining Boost": chip que concede tiro triplo (centro + asas).
PRIMEIRO_BONUS = 300  # Quadros até o primeiro chip cair (~5 s).
INTERVALO_BONUS = 660  # Quadros entre os chips seguintes (~11 s).
DURACAO_TIRO_TRIPLO = 600  # Quadros com o tiro triplo ativo (~10 s).
TAMANHO_BONUS = 30
VELOCIDADE_QUEDA_BONUS = 2.4
TIPOS_BONUS = {
    "tiro_triplo": {
        "nome": "Retraining Boost",
        "sigla": "RT",
        "cor": COR_DESTAQUE,
    },
    "data_validator": {
        "nome": "Data Validator",
        "sigla": "DV",
        "cor": (92, 220, 255),
    },
    "auto_scaling": {
        "nome": "Auto-Scaling",
        "sigla": "AS",
        "cor": COR_VITORIA,
    },
}
DURACAO_DATA_VALIDATOR = 300
DURACAO_AUTO_SCALING = 300

# Combos recompensam acertos seguidos sem criar uma regra complexa.
DURACAO_COMBO = 150

# Chefe simples da última onda: representa a degradação do modelo.
VIDA_CHEFE = 18
PONTOS_CHEFE = 500
INTERVALO_ATAQUE_CHEFE = 105

# Faixa inferior da tela que os invasores não podem alcançar.
ALTURA_ZONA_CRITICA = 16
LIMITE_ZONA_CRITICA = ALTURA_TELA - ALTURA_ZONA_CRITICA

# Catálogo das anomalias de MLOps que invadem o pipeline.
# Cada tipo define aparência, velocidade de descida e pontos concedidos.
TIPOS_INVASORES = {
    "data_drift": {
        "nome": "Data Drift",
        "sigla": "DD",
        "cor": (255, 96, 96),
        "largura": 48,
        "altura": 38,
        "velocidade": 2.2,
        "pontos": 10,
    },
    "outlier_batch": {
        "nome": "Outlier Batch",
        "sigla": "OB",
        "cor": (255, 168, 56),
        "largura": 42,
        "altura": 42,
        "velocidade": 2.8,
        "pontos": 15,
    },
    "schema_break": {
        "nome": "Schema Break",
        "sigla": "SB",
        "cor": (198, 124, 255),
        "largura": 56,
        "altura": 34,
        "velocidade": 2.4,
        "pontos": 20,
    },
    "latency_spike": {
        "nome": "Latency Spike",
        "sigla": "LS",
        "cor": (255, 224, 80),
        "largura": 34,
        "altura": 50,
        "velocidade": 3.4,
        "pontos": 25,
    },
    "corrupted_feature": {
        "nome": "Corrupted Feature",
        "sigla": "CF",
        "cor": (110, 235, 130),
        "largura": 40,
        "altura": 40,
        "velocidade": 3.0,
        "pontos": 30,
    },
}

# Configuração de cada onda: quantidade de invasores, intervalo entre
# surgimentos (em quadros), bônus de velocidade e tipos sorteados.
ONDAS = [
    {
        "quantidade": 8,
        "intervalo": 55,
        "velocidade_extra": 0.0,
        "tipos": ["data_drift"],
    },
    {
        "quantidade": 10,
        "intervalo": 48,
        "velocidade_extra": 0.3,
        "tipos": ["data_drift", "outlier_batch"],
    },
    {
        "quantidade": 12,
        "intervalo": 42,
        "velocidade_extra": 0.6,
        "tipos": ["data_drift", "outlier_batch", "schema_break"],
    },
    {
        "quantidade": 14,
        "intervalo": 36,
        "velocidade_extra": 0.9,
        "tipos": ["data_drift", "outlier_batch", "schema_break", "latency_spike"],
    },
    {
        "quantidade": 16,
        "intervalo": 30,
        "velocidade_extra": 1.2,
        "tipos": [
            "data_drift",
            "outlier_batch",
            "schema_break",
            "latency_spike",
            "corrupted_feature",
        ],
    },
]

# Quantidade máxima de pontuações mantidas no ranking.
TAMANHO_RANKING = 5

CAMINHO_RECORDE = "data/recorde.txt"
CAMINHO_RANKING = "data/ranking.txt"
CAMINHO_CONFIGURACOES = "data/configuracoes.txt"
CAMINHO_RANKING_DETALHADO = "data/ranking_detalhado.txt"
CAMINHO_RELATORIO = "data/ultima_partida.txt"
CAMINHO_SPRITES = "assets/imagens/spritesheet.bmp"
