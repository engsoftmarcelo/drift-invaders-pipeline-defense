"""Funções de lógica do jogo, sem dependência da janela do Pygame.

Todas as entidades são dicionários com as chaves "x", "y", "largura" e
"altura", agrupados em listas quando há vários elementos do mesmo tipo.
"""

import math
import random

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    VIDAS_INICIAIS,
    VELOCIDADE_JOGADOR,
    CORES_JOGADORES,
    TIPOS_INVASORES,
    TAMANHO_RANKING,
    TAMANHO_BONUS,
    VELOCIDADE_QUEDA_BONUS,
    DIFICULDADES,
    ONDAS,
    DURACAO_INVULNERABILIDADE,
    VIDA_CHEFE,
    PONTOS_CHEFE,
)


def calcular_pontos(pontos_atual, pontos_ganhos):
    """Soma os pontos ganhos à pontuação atual."""
    return pontos_atual + pontos_ganhos


def tomar_dano(vida_atual, dano):
    """Reduz a vida atual com base no dano recebido."""
    return vida_atual - dano


def jogador_perdeu(vidas):
    """Indica se o jogador ficou sem vidas."""
    return vidas <= 0


def limitar_valor(valor, minimo, maximo):
    """Mantém um valor dentro do intervalo [minimo, maximo]."""
    if valor < minimo:
        return minimo
    if valor > maximo:
        return maximo
    return valor


def verificar_colisao(ret_1, ret_2):
    """Verifica sobreposição entre dois retângulos representados por dicionários."""
    return (
        ret_1["x"] < ret_2["x"] + ret_2["largura"]
        and ret_1["x"] + ret_1["largura"] > ret_2["x"]
        and ret_1["y"] < ret_2["y"] + ret_2["altura"]
        and ret_1["y"] + ret_1["altura"] > ret_2["y"]
    )


def expandir_retangulo(retangulo, margem):
    """Retorna uma cópia com margem extra, usada como assistência de acerto."""
    return {
        **retangulo,
        "x": retangulo["x"] - margem,
        "y": retangulo["y"] - margem,
        "largura": retangulo["largura"] + 2 * margem,
        "altura": retangulo["altura"] + 2 * margem,
    }


def obter_config_onda(numero_onda, dificuldade="normal"):
    """Combina os tipos da onda com os valores do nível selecionado."""
    indice = numero_onda - 1
    base = ONDAS[indice]
    ajustes = DIFICULDADES[dificuldade]
    return {
        "quantidade": ajustes["quantidades"][indice],
        "intervalo": ajustes["intervalos"][indice],
        "velocidade_extra": ajustes["velocidades_extras"][indice],
        "multiplicador_velocidade": ajustes["multiplicador_velocidade"],
        "tipos": list(base["tipos"]),
    }


def calcular_dano_protegido(dano, invulnerabilidade):
    """Limita o dano simultâneo e inicia proteção quando uma vida é perdida."""
    if dano <= 0 or invulnerabilidade > 0:
        return 0, invulnerabilidade
    return 1, DURACAO_INVULNERABILIDADE


def calcular_posicao_lane(indice_lane, total_lanes, largura_entidade):
    """Centraliza uma entidade em uma das faixas previsíveis da tela."""
    largura_lane = LARGURA_TELA / total_lanes
    centro = largura_lane * (indice_lane + 0.5)
    return int(limitar_valor(centro - largura_entidade / 2, 0, LARGURA_TELA - largura_entidade))


def criar_jogador(numero=1, total_jogadores=1):
    """Cria um Guardião na posição adequada ao modo de jogo escolhido."""
    if total_jogadores == 1:
        posicao_x = LARGURA_TELA // 2 - 28
    else:
        posicao_x = LARGURA_TELA * numero // (total_jogadores + 1) - 28

    return {
        "id": numero,
        "cor": CORES_JOGADORES.get(numero, CORES_JOGADORES[1]),
        "x": posicao_x,
        "y": ALTURA_TELA - 86,
        "largura": 56,
        "altura": 30,
        "velocidade": VELOCIDADE_JOGADOR,
        "vidas": VIDAS_INICIAIS,
        "cooldown_tiro": 0,
        # Quadros restantes do bônus de tiro triplo (0 = desativado).
        "tiro_triplo": 0,
    }


def criar_tiro(jogador):
    """Cria um tiro centralizado na parte superior do jogador."""
    largura_tiro = jogador.get("largura_tiro", 5)
    return {
        "x": jogador["x"] + jogador["largura"] // 2 - largura_tiro // 2,
        "y": jogador["y"] - 12,
        "largura": largura_tiro,
        "altura": 14,
        "velocidade": 13,
        "jogador": jogador.get("id", 1),
    }


def criar_tiros_do_jogador(jogador):
    """Cria os tiros de um disparo: um central ou três (centro + asas)."""
    tiros = [criar_tiro(jogador)]

    if jogador.get("tiro_triplo", 0) > 0:
        for proporcao in (0.08, 0.92):
            tiro_asa = criar_tiro(jogador)
            tiro_asa["x"] = (
                jogador["x"] + int(jogador["largura"] * proporcao)
                - tiro_asa["largura"] // 2
            )
            tiro_asa["y"] = jogador["y"] + 2
            tiros.append(tiro_asa)

    return tiros


def criar_bonus(x, tipo="tiro_triplo"):
    """Cria o chip de Retraining Boost caindo do topo da tela."""
    return {
        "tipo": tipo,
        "x": x,
        "y": -TAMANHO_BONUS,
        "largura": TAMANHO_BONUS,
        "altura": TAMANHO_BONUS,
        "velocidade": VELOCIDADE_QUEDA_BONUS,
        "fase": random.uniform(0, math.tau),
    }


def mover_bonus(lista_bonus):
    """Faz os chips de bônus caírem e descarta os que saíram da tela."""
    for bonus in lista_bonus:
        bonus["y"] += bonus["velocidade"]

    return [bonus for bonus in lista_bonus if bonus["y"] < ALTURA_TELA]


def coletar_bonus(jogador, lista_bonus):
    """Remove e retorna os chips de bônus que o jogador alcançou."""
    coletados = []

    for bonus in lista_bonus[:]:
        if verificar_colisao(jogador, bonus):
            lista_bonus.remove(bonus)
            coletados.append(bonus)

    return coletados


def criar_invasor(tipo, x, velocidade_extra=0.0, multiplicador_velocidade=1.0):
    """Cria um invasor do tipo informado, surgindo acima da área visível."""
    dados_tipo = TIPOS_INVASORES[tipo]

    return {
        "tipo": tipo,
        "sigla": dados_tipo["sigla"],
        "cor": dados_tipo["cor"],
        "x": x,
        "y": -dados_tipo["altura"],
        "largura": dados_tipo["largura"],
        "altura": dados_tipo["altura"],
        "velocidade": (
            dados_tipo["velocidade"] + velocidade_extra
        ) * multiplicador_velocidade,
        "pontos": dados_tipo["pontos"],
        # Fase aleatória usada só na animação de balanço (não afeta a colisão).
        "fase": random.uniform(0, math.tau),
    }


def mover_tiros(tiros):
    """Desloca os tiros para cima e descarta os que saíram da tela."""
    for tiro in tiros:
        tiro["y"] -= tiro["velocidade"]

    return [tiro for tiro in tiros if tiro["y"] + tiro["altura"] > 0]


def mover_invasores(invasores, multiplicador=1.0):
    """Desloca os invasores em direção à base da tela."""
    for invasor in invasores:
        invasor["y"] += invasor["velocidade"] * multiplicador


def processar_tiros_acertando(tiros, invasores):
    """Remove pares tiro/invasor que colidiram.

    Retorna os pontos ganhos e a lista dos invasores destruídos, usada
    para desenhar as explosões na posição correta.
    """
    pontos_ganhos = 0
    destruidos = []

    for invasor in invasores[:]:
        for tiro in tiros[:]:
            if verificar_colisao(tiro, invasor):
                pontos_ganhos += invasor["pontos"]
                destruidos.append(invasor)
                tiros.remove(tiro)
                invasores.remove(invasor)
                break

    return pontos_ganhos, destruidos


def processar_tiros_acertando_por_jogador(tiros, invasores, margem_acerto=0):
    """Resolve acertos e separa a pontuação pelo autor de cada disparo.

    O dicionário retornado usa o identificador do jogador como chave. Isso
    mantém a regra simples e permite exibir placares individuais no modo local.
    """
    pontos_por_jogador = {}
    destruidos = []

    for invasor in invasores[:]:
        for tiro in tiros[:]:
            area_tiro = expandir_retangulo(tiro, margem_acerto)
            if verificar_colisao(area_tiro, invasor):
                jogador = tiro.get("jogador", 1)
                invasor["destruido_por"] = jogador
                pontos_por_jogador[jogador] = (
                    pontos_por_jogador.get(jogador, 0) + invasor["pontos"]
                )
                destruidos.append(invasor)
                tiros.remove(tiro)
                invasores.remove(invasor)
                break

    return pontos_por_jogador, destruidos


def remover_invasores_na_zona_critica(invasores, limite_y):
    """Remove e retorna os invasores que alcançaram a zona crítica."""
    escapados = []

    for invasor in invasores[:]:
        if invasor["y"] + invasor["altura"] >= limite_y:
            invasores.remove(invasor)
            escapados.append(invasor)

    return escapados


def colisoes_com_jogador(jogador, invasores):
    """Remove e retorna os invasores que atingiram o jogador."""
    impactos = []

    for invasor in invasores[:]:
        if verificar_colisao(jogador, invasor):
            invasores.remove(invasor)
            impactos.append(invasor)

    return impactos


def onda_finalizada(spawn_restantes, invasores):
    """Indica se a onda terminou: nada mais para surgir e tela limpa."""
    return spawn_restantes <= 0 and len(invasores) == 0


def eh_ultima_onda(onda_atual, total_ondas):
    """Indica se a onda atual é a última da partida."""
    return onda_atual >= total_ondas


def atualizar_recorde(pontos, recorde_atual):
    """Retorna o novo recorde e se ele deve ser gravado em arquivo."""
    if pontos > recorde_atual:
        return pontos, True

    return recorde_atual, False


def atualizar_ranking(ranking, pontos, limite=TAMANHO_RANKING):
    """Insere a pontuação no ranking, ordenando e mantendo só as maiores."""
    novo_ranking = ranking + [pontos]
    novo_ranking.sort(reverse=True)

    return novo_ranking[:limite]


def atualizar_ranking_detalhado(ranking, entrada, limite=50):
    """Insere uma entrada com contexto e mantém as maiores pontuações."""
    novo_ranking = ranking + [dict(entrada)]
    novo_ranking.sort(key=lambda item: item["pontos"], reverse=True)
    return novo_ranking[:limite]


def filtrar_ranking_detalhado(ranking, dificuldade, modo, limite=5):
    """Retorna o top da mesma dificuldade e quantidade de jogadores."""
    filtrado = [
        entrada
        for entrada in ranking
        if entrada["dificuldade"] == dificuldade and entrada["modo"] == modo
    ]
    filtrado.sort(key=lambda item: item["pontos"], reverse=True)
    return filtrado[:limite]


def criar_chefe():
    """Cria o chefe final Model Decay como um dicionário simples."""
    return {
        "tipo": "model_decay",
        "x": LARGURA_TELA // 2 - 95,
        "y": 100,
        "largura": 190,
        "altura": 72,
        "vida": VIDA_CHEFE,
        "vida_maxima": VIDA_CHEFE,
        "velocidade_x": 2.6,
        "pontos": PONTOS_CHEFE,
    }


def mover_chefe(chefe):
    """Move o chefe horizontalmente e inverte a direção nas bordas."""
    if chefe is None:
        return
    chefe["x"] += chefe["velocidade_x"]
    if chefe["x"] <= 30 or chefe["x"] + chefe["largura"] >= LARGURA_TELA - 30:
        chefe["velocidade_x"] *= -1
        chefe["x"] = limitar_valor(
            chefe["x"], 30, LARGURA_TELA - 30 - chefe["largura"]
        )


def processar_tiros_no_chefe(tiros, chefe, margem_acerto=0):
    """Aplica tiros ao chefe e retorna quantidade de acertos e derrota."""
    if chefe is None:
        return 0, False

    acertos = 0
    for tiro in tiros[:]:
        if verificar_colisao(expandir_retangulo(tiro, margem_acerto), chefe):
            tiros.remove(tiro)
            chefe["vida"] -= 1
            acertos += 1

    return acertos, chefe["vida"] <= 0


def criar_efeito_explosao(x, y, cor, quantidade=16, com_anel=True):
    """Cria as partículas (e o anel de choque) de uma explosão em (x, y)."""
    efeitos = []

    if com_anel:
        efeitos.append(
            {
                "tipo": "anel",
                "x": x,
                "y": y,
                "cor": cor,
                "raio": 3,
                "velocidade_raio": 2.4,
                "vida": 18,
                "vida_max": 18,
            }
        )

    for _ in range(quantidade):
        angulo = random.uniform(0, math.tau)
        rapidez = random.uniform(1.2, 5.0)
        vida = random.randint(16, 34)

        efeitos.append(
            {
                "tipo": "particula",
                "x": x,
                "y": y,
                "vx": math.cos(angulo) * rapidez,
                "vy": math.sin(angulo) * rapidez,
                "raio": random.randint(2, 4),
                "cor": cor,
                "vida": vida,
                "vida_max": vida,
            }
        )

    return efeitos


def atualizar_efeitos(efeitos):
    """Move as partículas, expande os anéis e descarta efeitos esgotados."""
    for efeito in efeitos:
        efeito["vida"] -= 1

        if efeito["tipo"] == "particula":
            efeito["x"] += efeito["vx"]
            efeito["y"] += efeito["vy"]
            # Leve arrasto e gravidade para o movimento parecer natural.
            efeito["vx"] *= 0.97
            efeito["vy"] = efeito["vy"] * 0.97 + 0.06
        else:
            efeito["raio"] += efeito["velocidade_raio"]

    return [efeito for efeito in efeitos if efeito["vida"] > 0]
