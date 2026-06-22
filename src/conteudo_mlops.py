"""Conteúdo educativo do jogo em dicionários fáceis de consultar e alterar."""


GLOSSARIO = {
    "data_drift": {
        "sigla": "DD",
        "nome": "Data Drift",
        "problema": "O comportamento dos dados mudou com o tempo.",
        "acao": "Comparar distribuições e avaliar um novo treinamento.",
    },
    "outlier_batch": {
        "sigla": "OB",
        "nome": "Outlier Batch",
        "problema": "Um lote contém valores muito fora do padrão.",
        "acao": "Validar os dados e colocar o lote suspeito em quarentena.",
    },
    "schema_break": {
        "sigla": "SB",
        "nome": "Schema Break",
        "problema": "Colunas, nomes ou formatos deixaram de ser compatíveis.",
        "acao": "Validar o schema e bloquear entradas incompatíveis.",
    },
    "latency_spike": {
        "sigla": "LS",
        "nome": "Latency Spike",
        "problema": "O serviço passou a demorar para responder.",
        "acao": "Medir gargalos, otimizar recursos ou aumentar a capacidade.",
    },
    "corrupted_feature": {
        "sigla": "CF",
        "nome": "Corrupted Feature",
        "problema": "Um atributo chegou ausente, inválido ou corrompido.",
        "acao": "Corrigir, imputar ou rejeitar o registro antes da previsão.",
    },
    "model_decay": {
        "sigla": "MD",
        "nome": "Model Decay",
        "problema": "O modelo perdeu qualidade conforme o ambiente mudou.",
        "acao": "Avaliar, retreinar, validar e implantar uma nova versão.",
    },
}


CENARIOS = {
    "operacao_completa": {
        "nome": "OPERAÇÃO COMPLETA",
        "descricao": "Todos os tipos aparecem de forma progressiva.",
        "tipos_por_onda": None,
    },
    "black_friday": {
        "nome": "BLACK FRIDAY",
        "descricao": "Picos de acesso aumentam outliers e latência.",
        "tipos_por_onda": [
            ["outlier_batch"],
            ["outlier_batch", "latency_spike"],
            ["data_drift", "outlier_batch", "latency_spike"],
            ["outlier_batch", "schema_break", "latency_spike"],
            ["data_drift", "outlier_batch", "latency_spike", "corrupted_feature"],
        ],
    },
    "migracao_v2": {
        "nome": "MIGRAÇÃO DE DADOS V2",
        "descricao": "Mudanças de formato elevam schema breaks e corrupção.",
        "tipos_por_onda": [
            ["schema_break"],
            ["schema_break", "corrupted_feature"],
            ["outlier_batch", "schema_break", "corrupted_feature"],
            ["data_drift", "schema_break", "corrupted_feature"],
            ["schema_break", "latency_spike", "corrupted_feature"],
        ],
    },
    "novo_mercado": {
        "nome": "ENTRADA EM NOVO MERCADO",
        "descricao": "Uma nova população provoca mudanças nos dados.",
        "tipos_por_onda": [
            ["data_drift"],
            ["data_drift", "outlier_batch"],
            ["data_drift", "outlier_batch", "corrupted_feature"],
            ["data_drift", "schema_break", "corrupted_feature"],
            ["data_drift", "outlier_batch", "schema_break", "latency_spike"],
        ],
    },
}


ORDEM_CENARIOS = list(CENARIOS.keys())


def proximo_cenario(cenario_atual):
    """Devolve o próximo cenário da lista, voltando ao primeiro no final."""
    try:
        indice = ORDEM_CENARIOS.index(cenario_atual)
    except ValueError:
        return ORDEM_CENARIOS[0]
    return ORDEM_CENARIOS[(indice + 1) % len(ORDEM_CENARIOS)]
