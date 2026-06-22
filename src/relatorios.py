"""Métricas e relatório textual da partida, sem depender da janela do Pygame."""


def criar_metricas():
    """Cria os contadores usados durante uma partida."""
    return {
        "tiros_disparados": 0,
        "acertos": 0,
        "destruidos_por_tipo": {},
        "escaparam": 0,
        "colisoes": 0,
        "danos": 0,
        "tempo_resposta_total": 0,
        "tempo_resposta_amostras": 0,
        "combo_atual": 0,
        "combo_maximo": 0,
        "bonus_coletados": {},
    }


def porcentagem(parte, total):
    """Calcula uma porcentagem segura quando o total pode ser zero."""
    if total <= 0:
        return 0.0
    return 100.0 * parte / total


def criar_resumo(metricas, duracao_segundos, dificuldade, modo, cenario):
    """Transforma métricas em dados fáceis de desenhar e salvar."""
    destruidos = sum(metricas["destruidos_por_tipo"].values())
    total_ameacas = destruidos + metricas["escaparam"] + metricas["colisoes"]
    tempo_medio = 0.0
    if metricas["tempo_resposta_amostras"] > 0:
        tempo_medio = (
            metricas["tempo_resposta_total"]
            / metricas["tempo_resposta_amostras"]
            / 60
        )

    return {
        "duracao_segundos": int(duracao_segundos),
        "dificuldade": dificuldade,
        "modo": "COOP" if modo == 2 else "SOLO",
        "cenario": cenario,
        "precisao": porcentagem(metricas["acertos"], metricas["tiros_disparados"]),
        "contencao": porcentagem(destruidos, total_ameacas),
        "destruidos": destruidos,
        "escaparam": metricas["escaparam"],
        "colisoes": metricas["colisoes"],
        "danos": metricas["danos"],
        "combo_maximo": metricas["combo_maximo"],
        "tempo_medio_resposta": tempo_medio,
        "destruidos_por_tipo": dict(metricas["destruidos_por_tipo"]),
        "bonus_coletados": dict(metricas["bonus_coletados"]),
    }


def recomendacao_mlops(resumo):
    """Escolhe uma dica simples a partir do que aconteceu na partida."""
    if resumo["escaparam"] > 3:
        return "Muitos alertas escaparam: priorize ameaças próximas da zona crítica."
    if resumo["precisao"] < 35:
        return "Precisão baixa: use os guias de mira e espere o alvo entrar na faixa."
    if resumo["contencao"] >= 90:
        return "Excelente contenção: monitoramento e resposta rápida protegeram o modelo."
    return "Boa operação: continue observando dados, qualidade e latência do modelo."


def salvar_relatorio(caminho, resumo):
    """Grava a última partida em texto legível por qualquer editor."""
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("RELATÓRIO DE OPERAÇÃO MLOps\n")
        arquivo.write("=" * 34 + "\n")
        for chave, valor in resumo.items():
            arquivo.write(f"{chave}: {valor}\n")
        arquivo.write(f"recomendacao: {recomendacao_mlops(resumo)}\n")
