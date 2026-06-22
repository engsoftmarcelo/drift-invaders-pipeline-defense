"""Geração e desenho dos elementos visuais do jogo.

Nenhum asset externo é usado: todos os gráficos são desenhados pelo
próprio Pygame. Os sprites são pré-renderizados em dobro de resolução
e reduzidos com suavização, o que deixa os contornos lisos.
"""

import math
import random

import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    BRANCO,
    COR_FUNDO_TOPO,
    COR_FUNDO_BASE,
    COR_JOGADOR,
    COR_TIRO,
    COR_ZONA_CRITICA,
    COR_DESTAQUE,
    TIPOS_INVASORES,
)

# Folga ao redor do corpo dos sprites, usada pelo brilho e pela sigla.
MARGEM_SPRITE = 16


# ---------------------------------------------------------------------------
# Utilitários de cor e brilho
# ---------------------------------------------------------------------------


def misturar_cores(cor_1, cor_2, fator):
    """Interpola linearmente entre duas cores (fator de 0 a 1)."""
    return tuple(
        int(canal_1 + (canal_2 - canal_1) * fator)
        for canal_1, canal_2 in zip(cor_1, cor_2)
    )


def clarear(cor, fator):
    """Aproxima a cor do branco."""
    return misturar_cores(cor, BRANCO, fator)


def escurecer(cor, fator):
    """Aproxima a cor do preto."""
    return misturar_cores(cor, (0, 0, 0), fator)


def gerar_brilho(cor, raio, alfa_maximo=90):
    """Gera um halo circular suave (alfa maior no centro, nulo na borda)."""
    superficie = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)

    for passo in range(raio, 0, -1):
        alfa = int(alfa_maximo * (1 - passo / raio) ** 2)
        pygame.draw.circle(superficie, (*cor, alfa), (raio, raio), passo)

    return superficie


# ---------------------------------------------------------------------------
# Cenário: fundo, vinheta e estrelas
# ---------------------------------------------------------------------------


def criar_fundo(largura, altura):
    """Pré-renderiza o fundo: gradiente, nebulosas e grade de dados."""
    # Gradiente vertical desenhado em uma coluna e esticado na largura.
    coluna = pygame.Surface((1, altura))
    for y in range(altura):
        coluna.set_at((0, y), misturar_cores(COR_FUNDO_TOPO, COR_FUNDO_BASE, y / altura))
    fundo = pygame.transform.scale(coluna, (largura, altura))

    # Nebulosas suaves para dar profundidade ao espaço.
    nebulosas = [
        ((96, 64, 168), 320, 0.16, 0.28, 26),
        ((0, 140, 190), 280, 0.84, 0.18, 22),
        ((160, 48, 120), 360, 0.55, 0.88, 16),
        ((40, 90, 200), 240, 0.35, 0.55, 14),
    ]
    for cor, raio, posicao_x, posicao_y, alfa in nebulosas:
        halo = gerar_brilho(cor, raio, alfa)
        fundo.blit(halo, (int(posicao_x * largura) - raio, int(posicao_y * altura) - raio))

    # Grade discreta lembrando um painel de monitoramento de dados.
    grade = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for x in range(0, largura + 1, 64):
        pygame.draw.line(grade, (120, 160, 255, 10), (x, 0), (x, altura))
    for y in range(0, altura + 1, 64):
        pygame.draw.line(grade, (120, 160, 255, 7), (0, y), (largura, y))
    fundo.blit(grade, (0, 0))

    return fundo


def criar_vinheta(largura, altura, alfa_maximo=150):
    """Pré-renderiza um escurecimento suave nas bordas da tela."""
    pequena = pygame.Surface((64, 36), pygame.SRCALPHA)
    centro_x, centro_y = 31.5, 17.5
    distancia_max = math.hypot(centro_x, centro_y)

    for x in range(64):
        for y in range(36):
            proporcao = math.hypot(x - centro_x, y - centro_y) / distancia_max
            intensidade = max(0.0, (proporcao - 0.55) / 0.45)
            alfa = int(alfa_maximo * intensidade**1.6)
            pequena.set_at((x, y), (0, 0, 0, alfa))

    return pygame.transform.smoothscale(pequena, (largura, altura))


def criar_estrelas(quantidade=110):
    """Cria a lista de estrelas com profundidades (parallax) variadas."""
    estrelas = []

    for _ in range(quantidade):
        profundidade = random.random()
        estrelas.append(
            {
                "x": random.uniform(0, LARGURA_TELA),
                "y": random.uniform(0, ALTURA_TELA),
                "velocidade": 0.25 + profundidade * 1.5,
                "raio": 2 if profundidade > 0.78 else 1,
                "brilho": 90 + int(profundidade * 150),
                "fase": random.uniform(0, math.tau),
            }
        )

    return estrelas


def atualizar_estrelas(estrelas):
    """Faz as estrelas caírem lentamente, reaparecendo no topo."""
    for estrela in estrelas:
        estrela["y"] += estrela["velocidade"]

        if estrela["y"] > ALTURA_TELA:
            estrela["y"] = -2
            estrela["x"] = random.uniform(0, LARGURA_TELA)


def desenhar_estrelas(superficie, estrelas, tick):
    """Desenha as estrelas com uma cintilação sutil."""
    for estrela in estrelas:
        cintilacao = 0.72 + 0.28 * math.sin(tick * 0.05 + estrela["fase"])
        brilho = int(estrela["brilho"] * cintilacao)
        cor = (brilho, brilho, min(255, brilho + 25))

        if estrela["raio"] == 1:
            superficie.fill(cor, (int(estrela["x"]), int(estrela["y"]), 1, 1))
        else:
            pygame.draw.circle(
                superficie, cor, (int(estrela["x"]), int(estrela["y"])), 2
            )


# ---------------------------------------------------------------------------
# Sprites dos invasores (um desenho próprio por anomalia de MLOps)
# ---------------------------------------------------------------------------


def _novo_canvas(largura, altura):
    """Cria o canvas 2x de um sprite com margem para o brilho."""
    return pygame.Surface(
        ((largura + MARGEM_SPRITE * 2) * 2, (altura + MARGEM_SPRITE * 2) * 2),
        pygame.SRCALPHA,
    )


def _finalizar_canvas(canvas, largura, altura):
    """Reduz o canvas 2x para o tamanho final com suavização."""
    return pygame.transform.smoothscale(
        canvas, (largura + MARGEM_SPRITE * 2, altura + MARGEM_SPRITE * 2)
    )


def _desenhar_data_drift(canvas, m, largura_2, altura_2, cor):
    """Losango com uma onda atravessada: a distribuição que 'derivou'."""
    centro_x = m + largura_2 // 2
    centro_y = m + altura_2 // 2

    pontos = [
        (centro_x, m),
        (m + largura_2, centro_y),
        (centro_x, m + altura_2),
        (m, centro_y),
    ]
    pygame.draw.polygon(canvas, escurecer(cor, 0.25), pontos)

    # Faceta superior mais clara para dar volume.
    pygame.draw.polygon(
        canvas, clarear(cor, 0.18), [(centro_x, m), (m + largura_2, centro_y), (centro_x, centro_y)]
    )
    pygame.draw.polygon(canvas, clarear(cor, 0.4), pontos, 3)

    # Onda senoidal cruzando o corpo (o "drift" da distribuição).
    onda = []
    for passo in range(13):
        proporcao = passo / 12
        x = m + largura_2 * (0.16 + 0.68 * proporcao)
        y = centro_y + math.sin(proporcao * math.tau) * altura_2 * 0.16
        onda.append((x, y))
    pygame.draw.lines(canvas, clarear(cor, 0.75), False, onda, 3)


def _desenhar_outlier_batch(canvas, m, largura_2, altura_2, cor):
    """Aglomerado de pontos: um lote com valores fora da curva."""
    centro_x = m + largura_2 // 2
    centro_y = m + altura_2 // 2
    base = min(largura_2, altura_2)

    satelites = [
        (centro_x + base * 0.34, centro_y - base * 0.26),
        (centro_x - base * 0.36, centro_y - base * 0.18),
        (centro_x + base * 0.10, centro_y + base * 0.38),
    ]

    # Conexões finas entre o núcleo e os pontos fora da curva.
    for ponto in satelites:
        pygame.draw.line(canvas, escurecer(cor, 0.1), (centro_x, centro_y), ponto, 2)

    pygame.draw.circle(canvas, escurecer(cor, 0.25), (centro_x, centro_y), int(base * 0.30))
    pygame.draw.circle(canvas, clarear(cor, 0.35), (centro_x, centro_y), int(base * 0.30), 3)
    pygame.draw.circle(
        canvas, clarear(cor, 0.55), (int(centro_x - base * 0.08), int(centro_y - base * 0.10)), int(base * 0.08)
    )

    for ponto in satelites:
        pygame.draw.circle(canvas, clarear(cor, 0.12), (int(ponto[0]), int(ponto[1])), int(base * 0.12))
        pygame.draw.circle(canvas, clarear(cor, 0.5), (int(ponto[0]), int(ponto[1])), int(base * 0.12), 2)


def _desenhar_schema_break(canvas, m, largura_2, altura_2, cor):
    """Tabela partida ao meio por uma rachadura em zigue-zague."""
    centro_x = m + largura_2 // 2
    folga = largura_2 * 0.05

    rachadura = [
        centro_x - largura_2 * 0.02,
        centro_x - largura_2 * 0.10,
        centro_x + largura_2 * 0.05,
        centro_x - largura_2 * 0.08,
    ]
    alturas = [m, m + altura_2 * 0.35, m + altura_2 * 0.65, m + altura_2]

    esquerda = [(m, m), (rachadura[0] - folga, m)]
    esquerda += [(rachadura[i] - folga, alturas[i]) for i in range(1, 4)]
    esquerda += [(m, m + altura_2)]
    esquerda = [(x, y - 5) for x, y in esquerda]

    direita = [(rachadura[0] + folga, m), (m + largura_2, m), (m + largura_2, m + altura_2)]
    direita += [(rachadura[i] + folga, alturas[i]) for i in (3, 2, 1)]
    direita = [(x, y + 5) for x, y in direita]

    for metade in (esquerda, direita):
        pygame.draw.polygon(canvas, escurecer(cor, 0.3), metade)
        pygame.draw.polygon(canvas, clarear(cor, 0.35), metade, 3)

    # Linhas internas lembrando as colunas de um schema de dados.
    for proporcao in (0.35, 0.65):
        y = m + altura_2 * proporcao
        pygame.draw.line(canvas, clarear(cor, 0.15), (m + 6, y - 5), (rachadura[1] - folga - 4, y - 5), 2)
        pygame.draw.line(canvas, clarear(cor, 0.15), (rachadura[1] + folga + 4, y + 5), (m + largura_2 - 6, y + 5), 2)


def _desenhar_latency_spike(canvas, m, largura_2, altura_2, cor):
    """Raio vertical: o pico de latência na inferência."""
    relativos = [
        (0.66, 0.00),
        (0.18, 0.50),
        (0.46, 0.56),
        (0.28, 1.00),
        (0.86, 0.42),
        (0.56, 0.38),
        (0.84, 0.00),
    ]
    pontos = [(m + rx * largura_2, m + ry * altura_2) for rx, ry in relativos]
    pygame.draw.polygon(canvas, escurecer(cor, 0.12), pontos)
    pygame.draw.polygon(canvas, clarear(cor, 0.35), pontos, 3)

    # Raio interno mais claro, deslocado para o centro.
    internos = [
        (m + (0.5 + (rx - 0.5) * 0.5) * largura_2, m + (0.5 + (ry - 0.5) * 0.52) * altura_2)
        for rx, ry in relativos
    ]
    pygame.draw.polygon(canvas, clarear(cor, 0.65), internos)


def _desenhar_corrupted_feature(canvas, m, largura_2, altura_2, cor):
    """Bloco com fatias deslocadas, como um arquivo corrompido (glitch)."""
    altura_fatia = altura_2 * 0.27
    vao = altura_2 * 0.065
    deslocamentos = [-largura_2 * 0.07, largura_2 * 0.11, -largura_2 * 0.03]
    tons = [escurecer(cor, 0.1), clarear(cor, 0.18), escurecer(cor, 0.28)]

    for indice in range(3):
        x = m + deslocamentos[indice]
        y = m + indice * (altura_fatia + vao)
        retangulo = pygame.Rect(int(x), int(y), int(largura_2), int(altura_fatia))
        pygame.draw.rect(canvas, tons[indice], retangulo, border_radius=6)
        pygame.draw.rect(canvas, clarear(cor, 0.45), retangulo, 2, border_radius=6)

    # "Pixels mortos" e riscos de glitch.
    pygame.draw.rect(canvas, escurecer(cor, 0.7), (m + largura_2 * 0.30, m + altura_fatia * 0.3, 8, 8))
    pygame.draw.rect(canvas, escurecer(cor, 0.7), (m + largura_2 * 0.62, m + altura_2 * 0.72, 8, 8))
    pygame.draw.line(
        canvas, clarear(cor, 0.7),
        (m + largura_2 * 0.74, m + altura_2 * 0.42), (m + largura_2 * 1.02, m + altura_2 * 0.42), 3,
    )


_DESENHISTAS = {
    "data_drift": _desenhar_data_drift,
    "outlier_batch": _desenhar_outlier_batch,
    "schema_break": _desenhar_schema_break,
    "latency_spike": _desenhar_latency_spike,
    "corrupted_feature": _desenhar_corrupted_feature,
}


def gerar_sprites_invasores():
    """Pré-renderiza o sprite de cada tipo de invasor (com brilho e sigla)."""
    fonte_sigla = pygame.font.SysFont("consolas,couriernew", 26, bold=True)
    sprites = {}

    for tipo, dados in TIPOS_INVASORES.items():
        largura_2 = dados["largura"] * 2
        altura_2 = dados["altura"] * 2
        m = MARGEM_SPRITE * 2
        canvas = _novo_canvas(dados["largura"], dados["altura"])

        # Halo da cor do invasor atrás do corpo.
        raio_halo = int(max(largura_2, altura_2) * 0.72)
        halo = gerar_brilho(dados["cor"], raio_halo, 60)
        canvas.blit(
            halo,
            (m + largura_2 // 2 - raio_halo, m + altura_2 // 2 - raio_halo),
        )

        _DESENHISTAS[tipo](canvas, m, largura_2, altura_2, dados["cor"])

        # Sigla pequena abaixo do corpo, dentro da margem do sprite.
        texto = fonte_sigla.render(dados["sigla"], True, clarear(dados["cor"], 0.55))
        canvas.blit(texto, (canvas.get_width() // 2 - texto.get_width() // 2, m + altura_2 + 4))

        sprites[tipo] = _finalizar_canvas(canvas, dados["largura"], dados["altura"])

    return sprites


# ---------------------------------------------------------------------------
# Sprites do jogador e do tiro
# ---------------------------------------------------------------------------


def gerar_sprite_jogador(largura, altura, cor=COR_JOGADOR):
    """Pré-renderiza a nave do Guardião do Pipeline."""
    largura_2 = largura * 2
    altura_2 = altura * 2
    m = MARGEM_SPRITE * 2
    canvas = _novo_canvas(largura, altura)
    centro_x = m + largura_2 // 2

    # Asas traseiras.
    asa_esquerda = [
        (m + largura_2 * 0.00, m + altura_2 * 0.98),
        (m + largura_2 * 0.20, m + altura_2 * 0.34),
        (m + largura_2 * 0.36, m + altura_2 * 0.62),
        (m + largura_2 * 0.30, m + altura_2 * 0.98),
    ]
    asa_direita = [(2 * centro_x - x, y) for x, y in asa_esquerda]
    for asa in (asa_esquerda, asa_direita):
        pygame.draw.polygon(canvas, escurecer(cor, 0.45), asa)
        pygame.draw.polygon(canvas, misturar_cores(cor, (255, 255, 255), 0.1), asa, 2)

    # Fuselagem central.
    fuselagem = [
        (centro_x, m),
        (centro_x + largura_2 * 0.13, m + altura_2 * 0.40),
        (centro_x + largura_2 * 0.10, m + altura_2 * 0.94),
        (centro_x - largura_2 * 0.10, m + altura_2 * 0.94),
        (centro_x - largura_2 * 0.13, m + altura_2 * 0.40),
    ]
    pygame.draw.polygon(canvas, escurecer(cor, 0.18), fuselagem)

    # Faceta iluminada no dorso.
    faceta = [
        (centro_x, m + altura_2 * 0.05),
        (centro_x + largura_2 * 0.085, m + altura_2 * 0.42),
        (centro_x, m + altura_2 * 0.55),
        (centro_x - largura_2 * 0.085, m + altura_2 * 0.42),
    ]
    pygame.draw.polygon(canvas, clarear(cor, 0.3), faceta)
    pygame.draw.polygon(canvas, clarear(cor, 0.55), fuselagem, 2)

    # Cabine.
    cabine = pygame.Rect(0, 0, int(largura_2 * 0.12), int(altura_2 * 0.22))
    cabine.center = (centro_x, int(m + altura_2 * 0.38))
    pygame.draw.ellipse(canvas, (215, 248, 255), cabine)
    pygame.draw.ellipse(canvas, clarear(cor, 0.2), cabine, 2)

    # Motores junto à base (a chama é desenhada a cada quadro).
    for direcao in (-1, 1):
        motor = pygame.Rect(0, 0, int(largura_2 * 0.10), int(altura_2 * 0.14))
        motor.center = (int(centro_x + direcao * largura_2 * 0.10), int(m + altura_2 * 0.95))
        pygame.draw.rect(canvas, escurecer(cor, 0.55), motor, border_radius=4)

    return _finalizar_canvas(canvas, largura, altura)


def desenhar_jogador(superficie, jogador, tick, sprite, halo, animar=True):
    """Desenha o halo, a nave e as chamas animadas dos motores."""
    x = int(jogador["x"])
    y = int(jogador["y"])
    centro_x = x + jogador["largura"] // 2
    centro_y = y + jogador["altura"] // 2

    superficie.blit(halo, (centro_x - halo.get_width() // 2, centro_y + 8 - halo.get_height() // 2))
    superficie.blit(sprite, (x - MARGEM_SPRITE, y - MARGEM_SPRITE))

    # Chamas dos dois motores, com comprimento tremulante.
    cor_jogador = jogador.get("cor", COR_JOGADOR)
    base_y = y + jogador["altura"] - 2
    for direcao in (-1, 1):
        chama_x = centro_x + int(direcao * jogador["largura"] * 0.10)
        if animar:
            comprimento = 10 + random.randint(0, 6) + int(3 * math.sin(tick * 0.5))
        else:
            comprimento = 12
        pygame.draw.polygon(
            superficie,
            escurecer(cor_jogador, 0.25),
            [(chama_x - 4, base_y), (chama_x + 4, base_y), (chama_x, base_y + comprimento)],
        )
        pygame.draw.polygon(
            superficie,
            clarear(cor_jogador, 0.75),
            [(chama_x - 2, base_y), (chama_x + 2, base_y), (chama_x, base_y + int(comprimento * 0.55))],
        )


def gerar_sprite_tiro(largura, altura, cor=COR_TIRO):
    """Pré-renderiza o tiro: cápsula clara com halo verde-água."""
    largura_2 = largura * 2
    altura_2 = altura * 2
    m = MARGEM_SPRITE * 2
    canvas = _novo_canvas(largura, altura)

    raio_halo = int(altura_2 * 0.9)
    halo = gerar_brilho(cor, raio_halo, 80)
    canvas.blit(halo, (m + largura_2 // 2 - raio_halo, m + altura_2 // 2 - raio_halo))

    corpo = pygame.Rect(m, m, largura_2, altura_2)
    pygame.draw.rect(canvas, cor, corpo, border_radius=largura_2 // 2)
    nucleo = corpo.inflate(-largura_2 * 0.45, -altura_2 * 0.35)
    pygame.draw.rect(canvas, BRANCO, nucleo, border_radius=nucleo.width // 2)

    return _finalizar_canvas(canvas, largura, altura)


def gerar_sprite_bonus(tamanho, cor=COR_DESTAQUE):
    """Pré-renderiza o chip dourado de Retraining Boost (tiro triplo)."""
    lado_2 = tamanho * 2
    m = MARGEM_SPRITE * 2
    canvas = _novo_canvas(tamanho, tamanho)
    centro_x = m + lado_2 // 2
    centro_y = m + lado_2 // 2

    raio_halo = int(lado_2 * 0.9)
    halo = gerar_brilho(cor, raio_halo, 80)
    canvas.blit(halo, (centro_x - raio_halo, centro_y - raio_halo))

    # Hexágono do chip.
    raio = lado_2 / 2
    hexagono = [
        (centro_x - raio * 0.5, centro_y - raio * 0.87),
        (centro_x + raio * 0.5, centro_y - raio * 0.87),
        (centro_x + raio, centro_y),
        (centro_x + raio * 0.5, centro_y + raio * 0.87),
        (centro_x - raio * 0.5, centro_y + raio * 0.87),
        (centro_x - raio, centro_y),
    ]
    pygame.draw.polygon(canvas, escurecer(cor, 0.35), hexagono)
    pygame.draw.polygon(canvas, clarear(cor, 0.4), hexagono, 3)

    # Três mini-tiros lado a lado, indicando o disparo triplo.
    for deslocamento in (-1, 0, 1):
        pilula = pygame.Rect(0, 0, 7, 22 if deslocamento == 0 else 16)
        pilula.center = (centro_x + deslocamento * 13, centro_y)
        pygame.draw.rect(canvas, clarear(cor, 0.75), pilula, border_radius=3)

    # Sigla "3x" abaixo do chip, no mesmo estilo dos invasores.
    fonte = pygame.font.SysFont("consolas,couriernew", 26, bold=True)
    texto = fonte.render("3x", True, clarear(cor, 0.55))
    canvas.blit(texto, (canvas.get_width() // 2 - texto.get_width() // 2, m + lado_2 + 4))

    return _finalizar_canvas(canvas, tamanho, tamanho)


# ---------------------------------------------------------------------------
# Efeitos, zona crítica e ícones
# ---------------------------------------------------------------------------


def desenhar_efeitos(superficie, efeitos):
    """Desenha partículas e anéis de choque com desvanecimento."""
    for efeito in efeitos:
        proporcao = efeito["vida"] / efeito["vida_max"]

        if efeito["tipo"] == "anel":
            cor = misturar_cores((24, 28, 46), efeito["cor"], proporcao)
            pygame.draw.circle(
                superficie, cor,
                (int(efeito["x"]), int(efeito["y"])), int(efeito["raio"]), 2,
            )
        else:
            cor = misturar_cores((20, 24, 40), efeito["cor"], min(1.0, proporcao * 1.4))
            if proporcao > 0.7:
                cor = clarear(cor, (proporcao - 0.7) * 1.6)
            raio = max(1, int(efeito["raio"] * (0.45 + 0.55 * proporcao)))
            pygame.draw.circle(superficie, cor, (int(efeito["x"]), int(efeito["y"])), raio)


def criar_listras_zona(largura, altura_faixa):
    """Pré-renderiza o padrão de listras diagonais da zona crítica."""
    padrao = pygame.Surface((largura + 48, altura_faixa), pygame.SRCALPHA)

    for x in range(-altura_faixa, largura + 48, 24):
        pygame.draw.polygon(
            padrao,
            (*COR_ZONA_CRITICA, 110),
            [
                (x, altura_faixa),
                (x + altura_faixa, 0),
                (x + altura_faixa + 10, 0),
                (x + 10, altura_faixa),
            ],
        )

    return padrao


def desenhar_zona_critica(superficie, listras, tick, limite_y, altura_faixa):
    """Desenha a faixa proibida com listras rolando e linha pulsante."""
    pygame.draw.rect(
        superficie, (58, 16, 26), (0, limite_y, superficie.get_width(), altura_faixa)
    )

    deslocamento = (tick // 2) % 24
    superficie.blit(listras, (deslocamento - 24, limite_y))

    pulso = 0.5 + 0.5 * math.sin(tick * 0.12)
    cor_linha = misturar_cores((120, 40, 50), COR_ZONA_CRITICA, pulso)
    pygame.draw.line(
        superficie, cor_linha, (0, limite_y), (superficie.get_width(), limite_y), 2
    )


def gerar_icone_vida(ativa):
    """Pré-renderiza o escudo que representa uma vida do pipeline."""
    canvas = pygame.Surface((36, 44), pygame.SRCALPHA)
    pontos = [(4, 8), (18, 2), (32, 8), (32, 22), (18, 42), (4, 22)]

    if ativa:
        pygame.draw.polygon(canvas, escurecer(COR_JOGADOR, 0.15), pontos)
        pygame.draw.polygon(canvas, clarear(COR_JOGADOR, 0.45), pontos, 3)
        pygame.draw.line(canvas, clarear(COR_JOGADOR, 0.6), (18, 8), (18, 34), 3)
    else:
        pygame.draw.polygon(canvas, (38, 48, 70), pontos)
        pygame.draw.polygon(canvas, (90, 102, 130), pontos, 2)

    return pygame.transform.smoothscale(canvas, (18, 22))


def criar_icone_janela():
    """Desenha o ícone da janela: uma mini-nave sobre fundo escuro."""
    icone = pygame.Surface((64, 64), pygame.SRCALPHA)
    halo = gerar_brilho(COR_JOGADOR, 30, 110)
    icone.blit(halo, (2, 2))
    pygame.draw.polygon(icone, COR_JOGADOR, [(32, 8), (50, 50), (32, 40), (14, 50)])
    pygame.draw.polygon(icone, BRANCO, [(32, 8), (50, 50), (32, 40), (14, 50)], 2)

    return icone


# ---------------------------------------------------------------------------
# Utilitário do template (mantido para uso com spritesheets externas)
# ---------------------------------------------------------------------------


def pegar_sprite(local_arquivo, x, y, width, height, scale=1):
    """Corta um único elemento de uma spritesheet BMP e remove o fundo."""
    sheet = pygame.image.load(local_arquivo).convert()

    image = pygame.Surface((width, height))
    image.blit(sheet, (0, 0), (x, y, width, height))

    # A cor do canto superior esquerdo vira transparência do recorte.
    cor_do_fundo = image.get_at((0, 0))
    image.set_colorkey(cor_do_fundo)

    if scale != 1:
        image = pygame.transform.scale(image, (int(width * scale), int(height * scale)))

    return image
