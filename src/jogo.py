"""Loop principal do jogo: eventos, atualização do estado e desenho da tela."""

import math
import random
import sys

import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    TITULO_JOGO,
    CAMINHO_RECORDE,
    CAMINHO_RANKING,
    CAMINHO_CONFIGURACOES,
    CAMINHO_RANKING_DETALHADO,
    CAMINHO_RELATORIO,
    PRETO,
    BRANCO,
    COR_JOGADOR,
    COR_JOGADOR_2,
    CORES_JOGADORES,
    COR_TIRO,
    COR_ZONA_CRITICA,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
    COR_DESTAQUE,
    COR_VITORIA,
    FPS,
    COOLDOWN_TIRO,
    VIDAS_INICIAIS,
    TOTAL_ONDAS,
    DIFICULDADES,
    TIPOS_INVASORES,
    LIMITE_ZONA_CRITICA,
    ALTURA_ZONA_CRITICA,
    PRIMEIRO_BONUS,
    INTERVALO_BONUS,
    DURACAO_TIRO_TRIPLO,
    TAMANHO_BONUS,
    TIPOS_BONUS,
    DURACAO_DATA_VALIDATOR,
    DURACAO_AUTO_SCALING,
    DURACAO_COMBO,
    INTERVALO_ATAQUE_CHEFE,
    DURACAO_PREPARACAO_ONDA,
    DURACAO_AVISO_SPAWN,
    DURACAO_INVULNERABILIDADE,
    LIMIAR_PERIGO,
    MULTIPLICADOR_VELOCIDADE_ASSISTENCIA,
    VIDAS_EXTRAS_ASSISTENCIA,
    DERROTAS_PARA_OFERECER_ASSISTENCIA,
)
from src import funcoes
from src import sprites
from src import audio
from src import relatorios
from src.conteudo_mlops import (
    GLOSSARIO,
    CENARIOS,
    ORDEM_CENARIOS,
    proximo_cenario,
)
from src.dados import (
    carregar_recorde,
    salvar_recorde,
    carregar_ranking,
    salvar_ranking,
    carregar_configuracoes,
    salvar_configuracoes,
    carregar_ranking_detalhado,
    salvar_ranking_detalhado,
)


def inicializar_subsistema():
    """Inicializa o Pygame e pré-renderiza todos os recursos visuais."""
    pygame.init()

    # SCALED mantém a resolução lógica e escala para a janela ou tela cheia.
    try:
        tela = pygame.display.set_mode(
            (LARGURA_TELA, ALTURA_TELA), pygame.SCALED | pygame.RESIZABLE
        )
    except pygame.error:
        tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))

    pygame.display.set_caption(TITULO_JOGO)
    pygame.display.set_icon(sprites.criar_icone_janela())

    fontes = {
        "rotulo": pygame.font.SysFont("consolas,couriernew", 15, bold=True),
        "valor": pygame.font.SysFont("consolas,couriernew", 28, bold=True),
        "pequena": pygame.font.SysFont("consolas,couriernew", 16),
        "ranking": pygame.font.SysFont("consolas,couriernew", 24, bold=True),
        "texto": pygame.font.SysFont("bahnschrift,segoeui,verdana,arial", 26),
        "banner": pygame.font.SysFont("bahnschrift,segoeui,verdana,arial", 60, bold=True),
        "alerta": pygame.font.SysFont("bahnschrift,segoeui,verdana,arial", 42, bold=True),
        "titulo": pygame.font.SysFont("bahnschrift,segoeui,verdana,arial", 72, bold=True),
    }

    jogador_base = funcoes.criar_jogador()

    # Superfícies pré-renderizadas uma única vez (desempenho e nitidez).
    recursos = {
        "tela": tela,
        "relogio": pygame.time.Clock(),
        "fontes": fontes,
        "cena": pygame.Surface((LARGURA_TELA, ALTURA_TELA)).convert(),
        "fundo": sprites.criar_fundo(LARGURA_TELA, ALTURA_TELA).convert(),
        "vinheta": sprites.criar_vinheta(LARGURA_TELA, ALTURA_TELA).convert_alpha(),
        "estrelas": sprites.criar_estrelas(),
        "sprites_invasores": sprites.gerar_sprites_invasores(),
        "sprites_jogadores": {
            numero: sprites.gerar_sprite_jogador(
                jogador_base["largura"], jogador_base["altura"], cor
            )
            for numero, cor in CORES_JOGADORES.items()
        },
        "halos_jogadores": {
            numero: sprites.gerar_brilho(cor, 56, 70)
            for numero, cor in CORES_JOGADORES.items()
        },
        "sprites_tiros": {
            (numero, largura): sprites.gerar_sprite_tiro(largura, 14, cor)
            for numero, cor in CORES_JOGADORES.items()
            for largura in (5, 8, 9)
        },
        "sprites_bonus": {
            tipo: sprites.gerar_sprite_bonus(TAMANHO_BONUS, dados["cor"])
            for tipo, dados in TIPOS_BONUS.items()
        },
        "listras_zona": sprites.criar_listras_zona(LARGURA_TELA, ALTURA_ZONA_CRITICA),
        "icone_vida_ativa": sprites.gerar_icone_vida(True),
        "icone_vida_inativa": sprites.gerar_icone_vida(False),
        "flash_dano": pygame.Surface((LARGURA_TELA, ALTURA_TELA)).convert(),
        "overlay_fim": pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA),
        "sons": audio.inicializar_sons(),
    }
    recursos["flash_dano"].fill((255, 64, 80))
    recursos["overlay_fim"].fill((6, 9, 18, 205))

    return recursos


def tocar_som(estado_jogo, recursos, nome):
    """Toca um efeito respeitando a preferência de volume atual."""
    audio.tocar(
        recursos["sons"], nome, estado_jogo["preferencias"]["nivel_volume"]
    )


def construir_estado_inicial(
    modo_jogo=None,
    dificuldade="normal",
    preferencias=None,
    mostrar_introducao=False,
    cenario="operacao_completa",
):
    """Constrói o menu ou uma partida com preferências acessíveis preservadas."""
    if dificuldade not in DIFICULDADES:
        dificuldade = "normal"
    if cenario not in CENARIOS:
        cenario = "operacao_completa"

    preferencias_padrao = {
        "nivel_volume": 1,
        "efeitos_reduzidos": False,
        "derrotas_consecutivas": 0,
        "assistencia": False,
        "alto_contraste": False,
        "iniciais": "JOG",
    }
    if preferencias:
        preferencias_padrao.update(preferencias)

    config_dificuldade = DIFICULDADES[dificuldade]
    jogadores = []
    if modo_jogo in (1, 2):
        jogadores = [
            funcoes.criar_jogador(numero, modo_jogo)
            for numero in range(1, modo_jogo + 1)
        ]
        for jogador in jogadores:
            jogador["largura_tiro"] = config_dificuldade["largura_tiro"]
            jogador["cooldown_maximo"] = config_dificuldade["cooldown_tiro"]
            jogador["auto_scaling"] = 0

    vidas = config_dificuldade["vidas"]
    if preferencias_padrao["assistencia"]:
        vidas += VIDAS_EXTRAS_ASSISTENCIA

    estado_jogo = {
        "modo_jogo": modo_jogo,
        "dificuldade": dificuldade,
        "cenario": cenario,
        "preferencias": preferencias_padrao,
        "jogadores": jogadores,
        "vidas": vidas,
        "vidas_maximas": vidas,
        "tiros": [],
        "invasores": [],
        "bonus": [],
        "timer_bonus": PRIMEIRO_BONUS,
        "efeitos": [],
        "pontos": 0,
        "pontos_jogadores": {jogador["id"]: 0 for jogador in jogadores},
        "recorde": carregar_recorde(CAMINHO_RECORDE),
        "ranking": carregar_ranking(CAMINHO_RANKING),
        "ranking_detalhado": carregar_ranking_detalhado(
            CAMINHO_RANKING_DETALHADO
        ),
        "onda": 1,
        "spawn_restantes": 0,
        "timer_spawn": 0,
        "proximo_spawn": None,
        "preparacao_onda": 0,
        "invulnerabilidade": 0,
        "data_validator": 0,
        "tipos_apresentados": set(),
        "tutorial_atual": None,
        "pagina_introducao": 1,
        "metricas": relatorios.criar_metricas(),
        "combo_timer": 0,
        "chefe": None,
        "chefe_derrotado": False,
        "timer_ataque_chefe": INTERVALO_ATAQUE_CHEFE,
        "relatorio": None,
        "resultado_final": None,
        "status": (
            "jogando" if jogadores else (
                "introducao" if mostrar_introducao else "menu"
            )
        ),
        "tick": 0,
        "timer_banner": 0,
        "timer_dano": 0,
        "timer_mensagem_dano": 0,
        "timer_som_perigo": 0,
        "tremor": 0,
        "dados_salvos": False,
        "reiniciar_modo": None,
        "rodando": True,
    }

    if jogadores:
        iniciar_onda(estado_jogo)

    return estado_jogo


def iniciar_onda(estado_jogo, recursos=None):
    """Carrega a onda e inicia um período seguro de preparação."""
    config_onda = funcoes.obter_config_onda(
        estado_jogo["onda"], estado_jogo["dificuldade"]
    )
    tipos_cenario = CENARIOS[estado_jogo["cenario"]]["tipos_por_onda"]
    if tipos_cenario is not None:
        config_onda["tipos"] = list(tipos_cenario[estado_jogo["onda"] - 1])
    if estado_jogo["preferencias"]["assistencia"]:
        config_onda["multiplicador_velocidade"] *= (
            MULTIPLICADOR_VELOCIDADE_ASSISTENCIA
        )

    estado_jogo["config_onda"] = config_onda
    estado_jogo["spawn_restantes"] = config_onda["quantidade"]
    estado_jogo["timer_spawn"] = config_onda["intervalo"]
    estado_jogo["proximo_spawn"] = None
    estado_jogo["tiros"] = []
    estado_jogo["preparacao_onda"] = DURACAO_PREPARACAO_ONDA
    estado_jogo["timer_banner"] = DURACAO_PREPARACAO_ONDA
    estado_jogo["invulnerabilidade"] = DURACAO_INVULNERABILIDADE
    if recursos is not None:
        tocar_som(estado_jogo, recursos, "onda")


def alternar_tela_cheia():
    """Alterna entre janela e tela cheia (escala automática do SCALED)."""
    try:
        pygame.display.toggle_fullscreen()
    except pygame.error:
        # Alguns ambientes (ex.: testes sem vídeo) não suportam tela cheia.
        pass


def aplicar_dificuldade(estado_jogo, dificuldade):
    """Troca a dificuldade com regras simples e aplica os novos recursos."""
    if dificuldade not in DIFICULDADES:
        return
    antiga_maxima = estado_jogo.get("vidas_maximas", 0)
    estado_jogo["dificuldade"] = dificuldade
    config = DIFICULDADES[dificuldade]
    nova_maxima = config["vidas"]
    if estado_jogo["preferencias"]["assistencia"]:
        nova_maxima += VIDAS_EXTRAS_ASSISTENCIA

    diferenca = nova_maxima - antiga_maxima
    estado_jogo["vidas_maximas"] = nova_maxima
    if diferenca > 0:
        estado_jogo["vidas"] += diferenca
    estado_jogo["vidas"] = min(estado_jogo["vidas"], nova_maxima)

    for jogador in estado_jogo["jogadores"]:
        jogador["largura_tiro"] = config["largura_tiro"]
        jogador["cooldown_maximo"] = config["cooldown_tiro"]

    if estado_jogo["jogadores"] and "config_onda" in estado_jogo:
        nova_onda = funcoes.obter_config_onda(estado_jogo["onda"], dificuldade)
        tipos_cenario = CENARIOS[estado_jogo["cenario"]]["tipos_por_onda"]
        if tipos_cenario is not None:
            nova_onda["tipos"] = list(tipos_cenario[estado_jogo["onda"] - 1])
        if estado_jogo["preferencias"]["assistencia"]:
            nova_onda["multiplicador_velocidade"] *= (
                MULTIPLICADOR_VELOCIDADE_ASSISTENCIA
            )
        estado_jogo["config_onda"] = nova_onda


def disparar_jogador(estado_jogo, jogador, recursos):
    """Dispara quando a recarga permite; funciona com toque ou tecla segurada."""
    if jogador["cooldown_tiro"] > 0 or estado_jogo["preparacao_onda"] > 0:
        return False

    novos_tiros = funcoes.criar_tiros_do_jogador(jogador)
    estado_jogo["tiros"] += novos_tiros
    cooldown = jogador.get("cooldown_maximo", COOLDOWN_TIRO)
    if jogador.get("auto_scaling", 0) > 0:
        cooldown = max(6, cooldown // 2)
    jogador["cooldown_tiro"] = cooldown
    estado_jogo["metricas"]["tiros_disparados"] += len(novos_tiros)
    quantidade_faiscas = 1 if estado_jogo["preferencias"]["efeitos_reduzidos"] else 3

    for tiro in novos_tiros:
        estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
            tiro["x"] + tiro["largura"] // 2,
            tiro["y"] + 4,
            jogador["cor"],
            quantidade=quantidade_faiscas,
            com_anel=False,
        )

    tocar_som(estado_jogo, recursos, "tiro")
    return True


def capturar_inputs(estado_jogo, recursos):
    """Captura eventos do Pygame e atualiza o estado do jogo."""
    for evento in pygame.event.get():
        # Solicita o encerramento ao fechar a janela.
        if evento.type == pygame.QUIT:
            estado_jogo["rodando"] = False

        # Trata comandos acionados pelo pressionamento de teclas.
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                estado_jogo["rodando"] = False

            if evento.key == pygame.K_F11:
                alternar_tela_cheia()

            if evento.key == pygame.K_v and estado_jogo["status"] != "nome":
                nivel = estado_jogo["preferencias"]["nivel_volume"]
                estado_jogo["preferencias"]["nivel_volume"] = (nivel + 1) % 3
                tocar_som(estado_jogo, recursos, "bonus")

            if evento.key == pygame.K_e and estado_jogo["status"] != "nome":
                atual = estado_jogo["preferencias"]["efeitos_reduzidos"]
                estado_jogo["preferencias"]["efeitos_reduzidos"] = not atual

            if evento.key == pygame.K_h and estado_jogo["status"] != "nome":
                atual = estado_jogo["preferencias"]["alto_contraste"]
                estado_jogo["preferencias"]["alto_contraste"] = not atual

            if estado_jogo["status"] == "introducao":
                if evento.key == pygame.K_LEFT:
                    estado_jogo["pagina_introducao"] = 1
                elif evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                    if estado_jogo["pagina_introducao"] == 1:
                        estado_jogo["pagina_introducao"] = 2
                    else:
                        estado_jogo["status"] = "menu"
                elif evento.key == pygame.K_m:
                    estado_jogo["status"] = "menu"
                continue

            if estado_jogo["status"] == "nome":
                if evento.key == pygame.K_RETURN:
                    if not estado_jogo["preferencias"]["iniciais"]:
                        estado_jogo["preferencias"]["iniciais"] = "JOG"
                    estado_jogo["status"] = "menu"
                elif evento.key == pygame.K_BACKSPACE:
                    estado_jogo["preferencias"]["iniciais"] = (
                        estado_jogo["preferencias"]["iniciais"][:-1]
                    )
                else:
                    letra = getattr(evento, "unicode", "").upper()
                    if letra.isalpha() and len(estado_jogo["preferencias"]["iniciais"]) < 3:
                        estado_jogo["preferencias"]["iniciais"] += letra
                continue

            if estado_jogo["status"] == "tutorial_tipo":
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    estado_jogo["status"] = "jogando"
                    estado_jogo["tutorial_atual"] = None
                continue

            if estado_jogo["status"] == "relatorio":
                if evento.key == pygame.K_t:
                    estado_jogo["status"] = estado_jogo["resultado_final"]
                elif evento.key == pygame.K_r:
                    estado_jogo["reiniciar_modo"] = estado_jogo["modo_jogo"]
                elif evento.key == pygame.K_m:
                    estado_jogo["reiniciar_modo"] = 0
                continue

            if estado_jogo["status"] == "menu":
                if evento.key == pygame.K_i:
                    estado_jogo["pagina_introducao"] = 1
                    estado_jogo["status"] = "introducao"
                    continue
                if evento.key == pygame.K_TAB:
                    estado_jogo["preferencias"]["iniciais"] = ""
                    estado_jogo["status"] = "nome"
                    continue
                if evento.key == pygame.K_c:
                    estado_jogo["cenario"] = proximo_cenario(
                        estado_jogo["cenario"]
                    )
                mapa_dificuldades = {
                    pygame.K_f: "facil",
                    pygame.K_n: "normal",
                    pygame.K_d: "dificil",
                }
                if evento.key in mapa_dificuldades:
                    estado_jogo["dificuldade"] = mapa_dificuldades[evento.key]

                if (
                    evento.key == pygame.K_a
                    and estado_jogo["preferencias"]["derrotas_consecutivas"]
                    >= DERROTAS_PARA_OFERECER_ASSISTENCIA
                ):
                    assistencia = estado_jogo["preferencias"]["assistencia"]
                    estado_jogo["preferencias"]["assistencia"] = not assistencia

                if evento.key in (pygame.K_1, pygame.K_KP1, pygame.K_RETURN):
                    estado_jogo["reiniciar_modo"] = 1
                elif evento.key in (pygame.K_2, pygame.K_KP2):
                    estado_jogo["reiniciar_modo"] = 2
                continue

            # P pausa e retoma sem alterar o estado das entidades.
            if evento.key == pygame.K_p and estado_jogo["status"] in (
                "jogando", "pausado"
            ):
                estado_jogo["status"] = (
                    "pausado" if estado_jogo["status"] == "jogando" else "jogando"
                )
                continue

            if estado_jogo["status"] == "pausado":
                mapa_pausa = {
                    pygame.K_f: "facil",
                    pygame.K_n: "normal",
                    pygame.K_d: "dificil",
                }
                if evento.key in mapa_pausa:
                    aplicar_dificuldade(estado_jogo, mapa_pausa[evento.key])
                continue

            if estado_jogo["status"] == "jogando":
                # O KEYDOWN dá resposta imediata; a leitura contínua mantém o tiro.
                comandos_tiro = {pygame.K_SPACE: 1}
                if estado_jogo["modo_jogo"] == 2:
                    comandos_tiro.update(
                        {
                            pygame.K_RETURN: 2,
                            pygame.K_KP0: 2,
                            pygame.K_RSHIFT: 2,
                            pygame.K_RCTRL: 2,
                        }
                    )

                numero_jogador = comandos_tiro.get(evento.key)
                if numero_jogador is not None:
                    jogador = estado_jogo["jogadores"][numero_jogador - 1]
                    disparar_jogador(estado_jogo, jogador, recursos)

            # Após vitória/derrota, R repete o modo e M volta ao menu.
            if estado_jogo["status"] in ("vitoria", "derrota"):
                if evento.key == pygame.K_r:
                    estado_jogo["reiniciar_modo"] = estado_jogo["modo_jogo"]
                elif evento.key == pygame.K_m:
                    estado_jogo["reiniciar_modo"] = 0
                elif evento.key == pygame.K_t:
                    estado_jogo["resultado_final"] = estado_jogo["status"]
                    estado_jogo["status"] = "relatorio"
                elif (
                    evento.key == pygame.K_a
                    and estado_jogo["status"] == "derrota"
                    and estado_jogo["preferencias"]["derrotas_consecutivas"]
                    >= DERROTAS_PARA_OFERECER_ASSISTENCIA
                ):
                    estado_jogo["preferencias"]["assistencia"] = True
                    estado_jogo["reiniciar_modo"] = estado_jogo["modo_jogo"]


def atualizar_cinematica(estado_jogo, recursos):
    """Atualiza as coordenadas das entidades armazenadas no estado do jogo."""
    teclas = pygame.key.get_pressed()

    for jogador in estado_jogo["jogadores"]:
        if estado_jogo["modo_jogo"] == 1:
            esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
            direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
        elif jogador["id"] == 1:
            esquerda, direita = teclas[pygame.K_a], teclas[pygame.K_d]
        else:
            esquerda, direita = teclas[pygame.K_LEFT], teclas[pygame.K_RIGHT]

        if esquerda:
            jogador["x"] -= jogador["velocidade"]
        if direita:
            jogador["x"] += jogador["velocidade"]

        jogador["x"] = funcoes.limitar_valor(
            jogador["x"], 0, LARGURA_TELA - jogador["largura"]
        )

        if jogador["cooldown_tiro"] > 0:
            jogador["cooldown_tiro"] -= 1

        if jogador["id"] == 1:
            atirando = teclas[pygame.K_SPACE]
        else:
            atirando = (
                teclas[pygame.K_RETURN]
                or teclas[pygame.K_KP0]
                or teclas[pygame.K_RSHIFT]
                or teclas[pygame.K_RCTRL]
            )
        if atirando:
            disparar_jogador(estado_jogo, jogador, recursos)

        if jogador["tiro_triplo"] > 0 and estado_jogo["preparacao_onda"] <= 0:
            jogador["tiro_triplo"] -= 1
        if jogador.get("auto_scaling", 0) > 0 and estado_jogo["preparacao_onda"] <= 0:
            jogador["auto_scaling"] -= 1

    # Durante a contagem os jogadores podem se posicionar, mas as ameaças param.
    if estado_jogo["preparacao_onda"] > 0:
        estado_jogo["preparacao_onda"] -= 1
        return

    if estado_jogo["invulnerabilidade"] > 0:
        estado_jogo["invulnerabilidade"] -= 1
    if estado_jogo["data_validator"] > 0:
        estado_jogo["data_validator"] -= 1
    if estado_jogo["combo_timer"] > 0:
        estado_jogo["combo_timer"] -= 1
    elif estado_jogo["metricas"]["combo_atual"] > 0:
        estado_jogo["metricas"]["combo_atual"] = 0

    # Desloca tiros, invasores e chips de bônus.
    estado_jogo["tiros"] = funcoes.mover_tiros(estado_jogo["tiros"])
    multiplicador_movimento = 0.62 if estado_jogo["data_validator"] > 0 else 1.0
    funcoes.mover_invasores(estado_jogo["invasores"], multiplicador_movimento)
    funcoes.mover_chefe(estado_jogo["chefe"])
    estado_jogo["bonus"] = funcoes.mover_bonus(estado_jogo["bonus"])


def gerar_invasores(estado_jogo):
    """Faz surgir os invasores da onda atual no ritmo configurado."""
    if estado_jogo["spawn_restantes"] <= 0:
        return

    config_onda = estado_jogo["config_onda"]

    if estado_jogo["proximo_spawn"] is None:
        tipo = random.choice(config_onda["tipos"])
        largura_tipo = TIPOS_INVASORES[tipo]["largura"]
        lane = random.randrange(9)
        posicao_x = funcoes.calcular_posicao_lane(lane, 9, largura_tipo)
        estado_jogo["proximo_spawn"] = {
            "tipo": tipo,
            "x": posicao_x,
            "lane": lane,
        }

    estado_jogo["timer_spawn"] -= 1

    if estado_jogo["timer_spawn"] <= 0:
        proximo = estado_jogo["proximo_spawn"]

        novo_invasor = funcoes.criar_invasor(
            proximo["tipo"],
            proximo["x"],
            config_onda["velocidade_extra"],
            config_onda["multiplicador_velocidade"],
        )
        novo_invasor["frame_spawn"] = estado_jogo["tick"]
        estado_jogo["invasores"].append(novo_invasor)

        estado_jogo["spawn_restantes"] -= 1
        estado_jogo["timer_spawn"] = config_onda["intervalo"]
        estado_jogo["proximo_spawn"] = None

        if proximo["tipo"] not in estado_jogo["tipos_apresentados"]:
            estado_jogo["tipos_apresentados"].add(proximo["tipo"])
            estado_jogo["tutorial_atual"] = proximo["tipo"]
            estado_jogo["status"] = "tutorial_tipo"


def atualizar_ataque_chefe(estado_jogo):
    """O chefe libera ameaças comuns em intervalos previsíveis."""
    chefe = estado_jogo["chefe"]
    if chefe is None:
        return

    estado_jogo["timer_ataque_chefe"] -= 1
    if estado_jogo["timer_ataque_chefe"] > 0:
        return

    tipo = random.choice(list(GLOSSARIO.keys())[:5])
    largura = TIPOS_INVASORES[tipo]["largura"]
    x = int(chefe["x"] + chefe["largura"] / 2 - largura / 2)
    invasor = funcoes.criar_invasor(tipo, x, velocidade_extra=0.25)
    invasor["y"] = chefe["y"] + chefe["altura"]
    invasor["frame_spawn"] = estado_jogo["tick"]
    estado_jogo["invasores"].append(invasor)
    estado_jogo["timer_ataque_chefe"] = INTERVALO_ATAQUE_CHEFE


def gerar_bonus(estado_jogo):
    """Deixa cair um chip de Retraining Boost de tempos em tempos."""
    if estado_jogo["timer_bonus"] > 0:
        estado_jogo["timer_bonus"] -= 1
    elif not estado_jogo["bonus"]:
        posicao_x = random.randint(40, LARGURA_TELA - 40 - TAMANHO_BONUS)
        tipo_bonus = random.choice(list(TIPOS_BONUS.keys()))
        estado_jogo["bonus"].append(funcoes.criar_bonus(posicao_x, tipo_bonus))
        estado_jogo["timer_bonus"] = INTERVALO_BONUS


def verificar_colisoes(estado_jogo, recursos):
    """Resolve colisões, aplica as regras de pontos/vidas e cria efeitos."""
    # O chip beneficia apenas o Guardião que o coletou.
    for jogador in estado_jogo["jogadores"]:
        for bonus_coletado in funcoes.coletar_bonus(jogador, estado_jogo["bonus"]):
            tipo_bonus = bonus_coletado["tipo"]
            if tipo_bonus == "tiro_triplo":
                jogador["tiro_triplo"] = DURACAO_TIRO_TRIPLO
            elif tipo_bonus == "data_validator":
                estado_jogo["data_validator"] = DURACAO_DATA_VALIDATOR
            elif tipo_bonus == "auto_scaling":
                jogador["auto_scaling"] = DURACAO_AUTO_SCALING

            contadores_bonus = estado_jogo["metricas"]["bonus_coletados"]
            contadores_bonus[tipo_bonus] = contadores_bonus.get(tipo_bonus, 0) + 1
            estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
                jogador["x"] + jogador["largura"] // 2,
                jogador["y"] + jogador["altura"] // 2,
                TIPOS_BONUS[tipo_bonus]["cor"],
                quantidade=18,
            )
            tocar_som(estado_jogo, recursos, "bonus")

    # Tiros pontuam para o autor e também para o total cooperativo.
    pontos_por_jogador, destruidos = funcoes.processar_tiros_acertando_por_jogador(
        estado_jogo["tiros"],
        estado_jogo["invasores"],
        DIFICULDADES[estado_jogo["dificuldade"]]["margem_acerto"],
    )
    for numero, pontos_ganhos in pontos_por_jogador.items():
        estado_jogo["pontos_jogadores"][numero] = funcoes.calcular_pontos(
            estado_jogo["pontos_jogadores"].get(numero, 0), pontos_ganhos
        )
        estado_jogo["pontos"] = funcoes.calcular_pontos(
            estado_jogo["pontos"], pontos_ganhos
        )

    for invasor in destruidos:
        tipo = invasor["tipo"]
        contagem_tipos = estado_jogo["metricas"]["destruidos_por_tipo"]
        contagem_tipos[tipo] = contagem_tipos.get(tipo, 0) + 1
        estado_jogo["metricas"]["acertos"] += 1

        if "frame_spawn" in invasor:
            tempo_resposta = estado_jogo["tick"] - invasor["frame_spawn"]
            estado_jogo["metricas"]["tempo_resposta_total"] += tempo_resposta
            estado_jogo["metricas"]["tempo_resposta_amostras"] += 1
        else:
            tempo_resposta = 9999

        estado_jogo["metricas"]["combo_atual"] += 1
        combo = estado_jogo["metricas"]["combo_atual"]
        estado_jogo["metricas"]["combo_maximo"] = max(
            estado_jogo["metricas"]["combo_maximo"], combo
        )
        estado_jogo["combo_timer"] = DURACAO_COMBO

        bonus_combo = (combo // 5) * 5
        bonus_rapido = 5 if tempo_resposta <= 120 else 0
        bonus_total = bonus_combo + bonus_rapido
        autor = invasor.get("destruido_por", 1)
        estado_jogo["pontos"] += bonus_total
        estado_jogo["pontos_jogadores"][autor] = (
            estado_jogo["pontos_jogadores"].get(autor, 0) + bonus_total
        )

        estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
            invasor["x"] + invasor["largura"] // 2,
            invasor["y"] + invasor["altura"] // 2,
            invasor["cor"],
        )
    if destruidos:
        tocar_som(estado_jogo, recursos, "acerto")

    # Tiros restantes podem atingir o chefe Model Decay.
    acertos_chefe, chefe_derrotado = funcoes.processar_tiros_no_chefe(
        estado_jogo["tiros"],
        estado_jogo["chefe"],
        DIFICULDADES[estado_jogo["dificuldade"]]["margem_acerto"],
    )
    if acertos_chefe:
        estado_jogo["metricas"]["acertos"] += acertos_chefe
        tocar_som(estado_jogo, recursos, "acerto")
    if chefe_derrotado:
        chefe = estado_jogo["chefe"]
        estado_jogo["pontos"] += chefe["pontos"]
        estado_jogo["metricas"]["destruidos_por_tipo"]["model_decay"] = 1
        estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
            chefe["x"] + chefe["largura"] // 2,
            chefe["y"] + chefe["altura"] // 2,
            COR_DESTAQUE,
            quantidade=42,
        )
        estado_jogo["chefe"] = None
        estado_jogo["chefe_derrotado"] = True
        tocar_som(estado_jogo, recursos, "vitoria")

    # Invasores que alcançam a zona crítica ou o jogador custam vidas.
    escapados = funcoes.remover_invasores_na_zona_critica(
        estado_jogo["invasores"], LIMITE_ZONA_CRITICA
    )
    for invasor in escapados:
        estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
            invasor["x"] + invasor["largura"] // 2,
            LIMITE_ZONA_CRITICA - 6,
            COR_ZONA_CRITICA,
            quantidade=10,
        )
    estado_jogo["metricas"]["escaparam"] += len(escapados)

    impactos = []
    for jogador in estado_jogo["jogadores"]:
        impactos_jogador = funcoes.colisoes_com_jogador(
            jogador, estado_jogo["invasores"]
        )
        impactos += impactos_jogador
        for invasor in impactos_jogador:
            estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
                jogador["x"] + jogador["largura"] // 2,
                jogador["y"] + jogador["altura"] // 2,
                invasor["cor"],
            )
    estado_jogo["metricas"]["colisoes"] += len(impactos)

    if escapados or impactos:
        estado_jogo["metricas"]["combo_atual"] = 0
        estado_jogo["combo_timer"] = 0

    dano_total = len(escapados) + len(impactos)
    dano, protecao = funcoes.calcular_dano_protegido(
        dano_total, estado_jogo["invulnerabilidade"]
    )
    if dano > 0:
        estado_jogo["metricas"]["danos"] += dano
        estado_jogo["vidas"] = funcoes.tomar_dano(estado_jogo["vidas"], dano)
        estado_jogo["invulnerabilidade"] = protecao
        estado_jogo["timer_dano"] = 20
        estado_jogo["timer_mensagem_dano"] = 65
        estado_jogo["tremor"] = 0 if estado_jogo["preferencias"]["efeitos_reduzidos"] else 10
        tocar_som(estado_jogo, recursos, "dano")


def atualizar_alerta_perigo(estado_jogo, recursos):
    """Emite um aviso espaçado quando há uma anomalia perto da base."""
    if estado_jogo["timer_som_perigo"] > 0:
        estado_jogo["timer_som_perigo"] -= 1
        return

    limite = LIMITE_ZONA_CRITICA * LIMIAR_PERIGO
    if any(invasor["y"] + invasor["altura"] >= limite for invasor in estado_jogo["invasores"]):
        tocar_som(estado_jogo, recursos, "perigo")
        estado_jogo["timer_som_perigo"] = 36


def atualizar_regras(estado_jogo, recursos):
    """Avalia derrota, conclusão de onda e vitória da partida."""
    if funcoes.jogador_perdeu(estado_jogo["vidas"]):
        estado_jogo["status"] = "derrota"
        estado_jogo["resultado_final"] = "derrota"

        # Explosão final de todos os Guardiões.
        for jogador in estado_jogo["jogadores"]:
            centro_x = jogador["x"] + jogador["largura"] // 2
            centro_y = jogador["y"] + jogador["altura"] // 2
            for deslocamento in (-18, 0, 18):
                estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
                    centro_x + deslocamento,
                    centro_y,
                    jogador["cor"],
                    quantidade=18,
                )
        estado_jogo["tremor"] = (
            0 if estado_jogo["preferencias"]["efeitos_reduzidos"] else 18
        )
        estado_jogo["timer_dano"] = 24
        return

    if funcoes.onda_finalizada(
        estado_jogo["spawn_restantes"], estado_jogo["invasores"]
    ):
        if funcoes.eh_ultima_onda(estado_jogo["onda"], TOTAL_ONDAS):
            if estado_jogo["chefe"] is None and not estado_jogo["chefe_derrotado"]:
                estado_jogo["chefe"] = funcoes.criar_chefe()
                estado_jogo["timer_ataque_chefe"] = INTERVALO_ATAQUE_CHEFE
                estado_jogo["tutorial_atual"] = "model_decay"
                estado_jogo["status"] = "tutorial_tipo"
                return
            if estado_jogo["chefe"] is not None:
                return

            estado_jogo["status"] = "vitoria"
            estado_jogo["resultado_final"] = "vitoria"
            tocar_som(estado_jogo, recursos, "vitoria")

            # Pequena celebração de partículas.
            for _ in range(4):
                estado_jogo["efeitos"] += funcoes.criar_efeito_explosao(
                    random.randint(160, LARGURA_TELA - 160),
                    random.randint(120, 320),
                    random.choice([COR_DESTAQUE, COR_JOGADOR, COR_VITORIA]),
                    quantidade=14,
                )
        else:
            estado_jogo["onda"] += 1
            iniciar_onda(estado_jogo, recursos)


def finalizar_partida(estado_jogo):
    """Grava recorde e ranking em arquivo uma única vez ao fim da partida."""
    if estado_jogo["dados_salvos"]:
        return

    novo_recorde, deve_salvar = funcoes.atualizar_recorde(
        estado_jogo["pontos"], estado_jogo["recorde"]
    )

    if deve_salvar:
        salvar_recorde(CAMINHO_RECORDE, novo_recorde)
        estado_jogo["recorde"] = novo_recorde

    estado_jogo["ranking"] = funcoes.atualizar_ranking(
        estado_jogo["ranking"], estado_jogo["pontos"]
    )
    salvar_ranking(CAMINHO_RANKING, estado_jogo["ranking"])

    modo_ranking = "coop" if estado_jogo["modo_jogo"] == 2 else "solo"
    entrada_ranking = {
        "nome": estado_jogo["preferencias"].get("iniciais", "JOG")[:3].upper(),
        "pontos": estado_jogo["pontos"],
        "dificuldade": estado_jogo["dificuldade"],
        "modo": modo_ranking,
        "cenario": estado_jogo["cenario"],
        "assistencia": estado_jogo["preferencias"]["assistencia"],
    }
    estado_jogo["ranking_detalhado"] = funcoes.atualizar_ranking_detalhado(
        estado_jogo["ranking_detalhado"], entrada_ranking
    )
    salvar_ranking_detalhado(
        CAMINHO_RANKING_DETALHADO, estado_jogo["ranking_detalhado"]
    )

    estado_jogo["relatorio"] = relatorios.criar_resumo(
        estado_jogo["metricas"],
        estado_jogo["tick"] / FPS,
        estado_jogo["dificuldade"],
        estado_jogo["modo_jogo"],
        estado_jogo["cenario"],
    )
    relatorios.salvar_relatorio(CAMINHO_RELATORIO, estado_jogo["relatorio"])

    if estado_jogo["status"] == "derrota":
        estado_jogo["preferencias"]["derrotas_consecutivas"] += 1
    else:
        estado_jogo["preferencias"]["derrotas_consecutivas"] = 0

    estado_jogo["dados_salvos"] = True


def atualizar_visuais(estado_jogo, recursos):
    """Avança animações que rodam mesmo com a partida encerrada."""
    estado_jogo["tick"] += 1
    if not estado_jogo["preferencias"]["efeitos_reduzidos"]:
        sprites.atualizar_estrelas(recursos["estrelas"])
    estado_jogo["efeitos"] = funcoes.atualizar_efeitos(estado_jogo["efeitos"])

    for temporizador in (
        "timer_dano", "timer_mensagem_dano", "tremor"
    ):
        if estado_jogo[temporizador] > 0:
            estado_jogo[temporizador] -= 1


def desenhar_entidades(estado_jogo, cena, recursos):
    """Desenha tiros, invasores e o jogador sobre o cenário."""
    # Guias curtas ajudam a alinhar os disparos sem mirar automaticamente.
    for jogador in estado_jogo["jogadores"]:
        centro_x = int(jogador["x"] + jogador["largura"] / 2)
        pygame.draw.line(
            cena,
            sprites.escurecer(jogador["cor"], 0.55),
            (centro_x, int(jogador["y"]) - 8),
            (centro_x, int(jogador["y"]) - 92),
            1,
        )

    # Prévia da faixa e do tipo do próximo invasor.
    proximo = estado_jogo.get("proximo_spawn")
    if (
        proximo is not None
        and estado_jogo["timer_spawn"] <= DURACAO_AVISO_SPAWN
        and estado_jogo["preparacao_onda"] <= 0
    ):
        dados_tipo = TIPOS_INVASORES[proximo["tipo"]]
        centro_x = proximo["x"] + dados_tipo["largura"] // 2
        aviso = pygame.Surface((86, 82), pygame.SRCALPHA)
        intensidade = 150 + int(80 * abs(math.sin(estado_jogo["tick"] * 0.2)))
        pygame.draw.rect(aviso, (*dados_tipo["cor"], 35), (25, 0, 36, 82))
        pygame.draw.polygon(
            aviso,
            (*dados_tipo["cor"], intensidade),
            [(43, 72), (32, 54), (54, 54)],
        )
        sigla = recursos["fontes"]["rotulo"].render(
            dados_tipo["sigla"], True, dados_tipo["cor"]
        )
        aviso.blit(sigla, sigla.get_rect(center=(43, 30)))
        cena.blit(aviso, (int(centro_x - 43), 56))

    for tiro in estado_jogo["tiros"]:
        cena.blit(
            recursos["sprites_tiros"][(tiro.get("jogador", 1), tiro["largura"])],
            (int(tiro["x"]) - sprites.MARGEM_SPRITE, int(tiro["y"]) - sprites.MARGEM_SPRITE),
        )

    for invasor in estado_jogo["invasores"]:
        # Balanço horizontal apenas visual (a colisão usa a posição real).
        if estado_jogo["preferencias"]["efeitos_reduzidos"]:
            balanco = 0
        else:
            balanco = int(3 * math.sin(estado_jogo["tick"] * 0.07 + invasor["fase"]))
        cena.blit(
            recursos["sprites_invasores"][invasor["tipo"]],
            (
                int(invasor["x"]) - sprites.MARGEM_SPRITE + balanco,
                int(invasor["y"]) - sprites.MARGEM_SPRITE,
            ),
        )
        if estado_jogo["preferencias"]["alto_contraste"]:
            pygame.draw.rect(
                cena,
                BRANCO,
                pygame.Rect(
                    int(invasor["x"]) - 3,
                    int(invasor["y"]) - 3,
                    invasor["largura"] + 6,
                    invasor["altura"] + 6,
                ),
                2,
                border_radius=6,
            )

        # Ameaças próximas da base recebem contorno e seta de alerta.
        if invasor["y"] + invasor["altura"] >= LIMITE_ZONA_CRITICA * LIMIAR_PERIGO:
            pulso = 2 if estado_jogo["preferencias"]["efeitos_reduzidos"] else (
                2 + int(2 * abs(math.sin(estado_jogo["tick"] * 0.14)))
            )
            area = pygame.Rect(
                int(invasor["x"]) - 5,
                int(invasor["y"]) - 5,
                invasor["largura"] + 10,
                invasor["altura"] + 10,
            )
            pygame.draw.rect(cena, COR_ZONA_CRITICA, area, pulso, border_radius=8)
            centro_x = area.centerx
            pygame.draw.polygon(
                cena,
                COR_ZONA_CRITICA,
                [(centro_x, area.top - 12), (centro_x - 6, area.top - 22), (centro_x + 6, area.top - 22)],
            )

    chefe = estado_jogo["chefe"]
    if chefe is not None:
        corpo = pygame.Rect(
            int(chefe["x"]), int(chefe["y"]), chefe["largura"], chefe["altura"]
        )
        pygame.draw.rect(cena, (48, 20, 72), corpo, border_radius=20)
        pygame.draw.rect(cena, (255, 92, 190), corpo, 3, border_radius=20)
        pygame.draw.line(cena, COR_DESTAQUE, corpo.midleft, corpo.midright, 3)
        nome_chefe = recursos["fontes"]["ranking"].render(
            "MODEL DECAY", True, COR_TEXTO
        )
        cena.blit(nome_chefe, nome_chefe.get_rect(center=corpo.center))
        barra_fundo = pygame.Rect(corpo.left, corpo.top - 18, corpo.width, 9)
        barra_vida = barra_fundo.copy()
        barra_vida.width = int(
            barra_fundo.width * chefe["vida"] / chefe["vida_maxima"]
        )
        pygame.draw.rect(cena, (55, 60, 78), barra_fundo, border_radius=4)
        pygame.draw.rect(cena, COR_ZONA_CRITICA, barra_vida, border_radius=4)

    # Chips de bônus com anel dourado pulsando.
    for bonus in estado_jogo["bonus"]:
        if estado_jogo["preferencias"]["efeitos_reduzidos"]:
            balanco = 0
        else:
            balanco = int(4 * math.sin(estado_jogo["tick"] * 0.06 + bonus["fase"]))
        cena.blit(
            recursos["sprites_bonus"][bonus["tipo"]],
            (
                int(bonus["x"]) - sprites.MARGEM_SPRITE + balanco,
                int(bonus["y"]) - sprites.MARGEM_SPRITE,
            ),
        )

        pulso = (
            0.5
            if estado_jogo["preferencias"]["efeitos_reduzidos"]
            else 0.5 + 0.5 * math.sin(estado_jogo["tick"] * 0.15 + bonus["fase"])
        )
        centro = (
            int(bonus["x"]) + bonus["largura"] // 2 + balanco,
            int(bonus["y"]) + bonus["altura"] // 2,
        )
        cor_bonus = TIPOS_BONUS[bonus["tipo"]]["cor"]
        cor_anel = sprites.misturar_cores((35, 40, 58), cor_bonus, 0.4 + 0.6 * pulso)
        pygame.draw.circle(cena, cor_anel, centro, int(bonus["largura"] * 0.8 + 4 * pulso), 2)
        sigla = recursos["fontes"]["rotulo"].render(
            TIPOS_BONUS[bonus["tipo"]]["sigla"], True, cor_bonus
        )
        cena.blit(sigla, sigla.get_rect(center=(centro[0], centro[1] + 28)))

    # As naves somem na derrota (restaram apenas as explosões).
    if estado_jogo["status"] != "derrota":
        for jogador in estado_jogo["jogadores"]:
            numero = jogador["id"]
            sprites.desenhar_jogador(
                cena,
                jogador,
                estado_jogo["tick"],
                recursos["sprites_jogadores"][numero],
                recursos["halos_jogadores"][numero],
                not estado_jogo["preferencias"]["efeitos_reduzidos"],
            )
            if estado_jogo["preferencias"]["alto_contraste"]:
                pygame.draw.rect(
                    cena,
                    BRANCO,
                    pygame.Rect(
                        int(jogador["x"]) - 4,
                        int(jogador["y"]) - 4,
                        jogador["largura"] + 8,
                        jogador["altura"] + 8,
                    ),
                    2,
                    border_radius=8,
                )

            if estado_jogo["invulnerabilidade"] > 0:
                centro = (
                    int(jogador["x"] + jogador["largura"] / 2),
                    int(jogador["y"] + jogador["altura"] / 2),
                )
                pulso_escudo = (
                    0 if estado_jogo["preferencias"]["efeitos_reduzidos"]
                    else int(3 * abs(math.sin(estado_jogo["tick"] * 0.15)))
                )
                pygame.draw.circle(
                    cena, jogador["cor"], centro, 38 + pulso_escudo, 2
                )

            # Canhões das asas acesos enquanto o tiro triplo está ativo.
            if jogador["tiro_triplo"] > 0:
                for proporcao in (0.08, 0.92):
                    ponta = (
                        int(jogador["x"] + jogador["largura"] * proporcao),
                        int(jogador["y"]) + 5,
                    )
                    pygame.draw.circle(cena, COR_DESTAQUE, ponta, 4)
                    pygame.draw.circle(cena, BRANCO, ponta, 2)


def desenhar_hud(estado_jogo, cena, recursos):
    """Desenha o painel superior com pontos, recorde, ondas e vidas."""
    fontes = recursos["fontes"]

    painel = pygame.Surface((LARGURA_TELA, 54), pygame.SRCALPHA)
    painel.fill((8, 14, 30, 165))
    pygame.draw.line(painel, (0, 225, 255, 60), (0, 53), (LARGURA_TELA, 53))
    cena.blit(painel, (0, 0))

    # Pontos à esquerda: placar individual no modo cooperativo.
    if estado_jogo["modo_jogo"] == 1:
        cena.blit(fontes["rotulo"].render("PONTOS", True, COR_TEXTO_SUAVE), (24, 8))
        cena.blit(
            fontes["valor"].render(f"{estado_jogo['pontos']:06d}", True, COR_TEXTO),
            (24, 22),
        )
        recorde_x = 200
    else:
        for numero, x in ((1, 24), (2, 148)):
            cor = CORES_JOGADORES[numero]
            cena.blit(fontes["rotulo"].render(f"P{numero}", True, cor), (x, 8))
            cena.blit(
                fontes["valor"].render(
                    f"{estado_jogo['pontos_jogadores'][numero]:05d}", True, cor
                ),
                (x, 22),
            )
        recorde_x = 292

    cena.blit(fontes["rotulo"].render("RECORDE", True, COR_TEXTO_SUAVE), (recorde_x, 8))
    cena.blit(
        fontes["valor"].render(f"{estado_jogo['recorde']:06d}", True, COR_DESTAQUE),
        (recorde_x, 22),
    )

    # Progresso das ondas no centro.
    nome_dificuldade = DIFICULDADES[estado_jogo["dificuldade"]]["nome"]
    if estado_jogo["preferencias"]["assistencia"]:
        nome_dificuldade += " + ASSIST"
    rotulo_onda = fontes["rotulo"].render(
        f"ONDA {estado_jogo['onda']}/{TOTAL_ONDAS}  •  {nome_dificuldade}",
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(rotulo_onda, (LARGURA_TELA // 2 - rotulo_onda.get_width() // 2, 8))

    espacamento = 22
    inicio_x = LARGURA_TELA // 2 - espacamento * (TOTAL_ONDAS - 1) // 2
    for indice in range(TOTAL_ONDAS):
        centro = (inicio_x + indice * espacamento, 36)
        if indice + 1 < estado_jogo["onda"]:
            pygame.draw.circle(cena, COR_JOGADOR, centro, 5)
        elif indice + 1 == estado_jogo["onda"]:
            pulso = 5 + int(1.5 + 1.5 * math.sin(estado_jogo["tick"] * 0.15))
            pygame.draw.circle(cena, COR_DESTAQUE, centro, pulso)
        else:
            pygame.draw.circle(cena, (80, 95, 130), centro, 5, 2)

    # Vidas do pipeline à direita.
    rotulo_vidas = fontes["rotulo"].render("PIPELINE", True, COR_TEXTO_SUAVE)
    cena.blit(rotulo_vidas, (LARGURA_TELA - 24 - rotulo_vidas.get_width(), 8))
    for indice in range(estado_jogo["vidas_maximas"]):
        ativa = indice < estado_jogo["vidas"]
        icone = recursos["icone_vida_ativa" if ativa else "icone_vida_inativa"]
        cena.blit(
            icone,
            (
                LARGURA_TELA - 24 - (estado_jogo["vidas_maximas"] - indice) * 26 + 4,
                26,
            ),
        )

    combo = estado_jogo["metricas"]["combo_atual"]
    if combo >= 2:
        texto_combo = fontes["ranking"].render(
            f"COMBO x{combo}", True, COR_DESTAQUE
        )
        fundo_combo = texto_combo.get_rect(
            center=(LARGURA_TELA // 2, 78)
        ).inflate(22, 10)
        pygame.draw.rect(cena, (12, 18, 36), fundo_combo, border_radius=9)
        pygame.draw.rect(cena, COR_DESTAQUE, fundo_combo, 1, border_radius=9)
        cena.blit(texto_combo, texto_combo.get_rect(center=fundo_combo.center))


def desenhar_indicador_bonus(estado_jogo, cena, recursos):
    """Mostra os bônus ativos com barras simples de duração."""
    fontes = recursos["fontes"]

    def desenhar_painel(x, y, texto, restante, total, cor):
        painel = pygame.Rect(x, y, 196, 36)
        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((8, 14, 30, 180))
        cena.blit(fundo, painel.topleft)
        pygame.draw.rect(cena, cor, painel, 1, border_radius=8)
        rotulo = fontes["rotulo"].render(texto, True, cor)
        cena.blit(rotulo, (painel.x + 12, painel.y + 5))
        barra_fundo = pygame.Rect(painel.x + 12, painel.y + 24, painel.width - 24, 5)
        pygame.draw.rect(cena, (60, 64, 80), barra_fundo, border_radius=3)
        barra = barra_fundo.copy()
        barra.width = max(2, int(barra_fundo.width * restante / total))
        pygame.draw.rect(cena, cor, barra, border_radius=3)

    for jogador in estado_jogo["jogadores"]:
        x = 24 if jogador["id"] == 1 else LARGURA_TELA - 220
        linha = 0
        if jogador["tiro_triplo"] > 0:
            desenhar_painel(
                x,
                ALTURA_TELA - 66 - linha * 42,
                f"P{jogador['id']}  RETRAINING",
                jogador["tiro_triplo"],
                DURACAO_TIRO_TRIPLO,
                TIPOS_BONUS["tiro_triplo"]["cor"],
            )
            linha += 1
        if jogador.get("auto_scaling", 0) > 0:
            desenhar_painel(
                x,
                ALTURA_TELA - 66 - linha * 42,
                f"P{jogador['id']}  AUTO-SCALING",
                jogador["auto_scaling"],
                DURACAO_AUTO_SCALING,
                TIPOS_BONUS["auto_scaling"]["cor"],
            )

    if estado_jogo["data_validator"] > 0:
        desenhar_painel(
            LARGURA_TELA // 2 - 98,
            ALTURA_TELA - 66,
            "EQUIPE  DATA VALIDATOR",
            estado_jogo["data_validator"],
            DURACAO_DATA_VALIDATOR,
            TIPOS_BONUS["data_validator"]["cor"],
        )


def desenhar_banner_onda(estado_jogo, cena, recursos):
    """Anuncia a onda atual com texto que surge e desaparece."""
    timer = estado_jogo["preparacao_onda"]
    alfa = int(
        255 * min(1.0, (DURACAO_PREPARACAO_ONDA - timer) / 10, timer / 25)
    )

    config_onda = estado_jogo["config_onda"]
    if estado_jogo["onda"] == 1:
        if estado_jogo["modo_jogo"] == 1:
            subtitulo = "A/D ou setas movem  •  SEGURE ESPAÇO para atirar"
        else:
            subtitulo = "P1: A/D + ESPAÇO  •  P2: SETAS + ENTER/SHIFT"
    else:
        novo_tipo = TIPOS_INVASORES[config_onda["tipos"][-1]]["nome"]
        subtitulo = f"Nova ameaça detectada: {novo_tipo}"

    contagem = max(1, math.ceil(timer / FPS))
    titulo = recursos["fontes"]["banner"].render(
        f"ONDA {estado_jogo['onda']}  •  {contagem}", True, COR_TEXTO
    )
    titulo.set_alpha(alfa)
    cena.blit(titulo, (LARGURA_TELA // 2 - titulo.get_width() // 2, 200))

    texto_sub = recursos["fontes"]["texto"].render(subtitulo, True, COR_TEXTO_SUAVE)
    texto_sub.set_alpha(alfa)
    cena.blit(texto_sub, (LARGURA_TELA // 2 - texto_sub.get_width() // 2, 268))


def desenhar_tela_final(estado_jogo, cena, recursos):
    """Desenha o resumo de vitória ou derrota sobre o campo de jogo."""
    fontes = recursos["fontes"]
    cena.blit(recursos["overlay_fim"], (0, 0))

    if estado_jogo["status"] == "vitoria":
        titulo = "PIPELINE PROTEGIDO!"
        cor_titulo = COR_VITORIA
        significado = "Monitoramento estabilizado: o modelo voltou a operar com dados confiáveis."
    else:
        titulo = "PIPELINE COMPROMETIDO"
        cor_titulo = COR_ZONA_CRITICA
        significado = "As anomalias degradaram a qualidade e a velocidade das previsões."

    # Título com um brilho simples (cópias translúcidas deslocadas).
    texto_titulo = fontes["titulo"].render(titulo, True, cor_titulo)
    brilho_titulo = texto_titulo.copy()
    brilho_titulo.set_alpha(70)
    posicao_titulo = texto_titulo.get_rect(center=(LARGURA_TELA // 2, 140))
    for deslocamento in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        cena.blit(brilho_titulo, posicao_titulo.move(deslocamento))
    cena.blit(texto_titulo, posicao_titulo)
    texto_significado = fontes["pequena"].render(
        significado, True, COR_TEXTO_SUAVE
    )
    cena.blit(
        texto_significado,
        texto_significado.get_rect(center=(LARGURA_TELA // 2, 196)),
    )

    # Painel central com pontuação e ranking.
    painel = pygame.Rect(0, 0, 520, 400)
    painel.center = (LARGURA_TELA // 2, 425)
    pygame.draw.rect(cena, (12, 18, 36), painel, border_radius=18)
    pygame.draw.rect(
        cena, sprites.misturar_cores((12, 18, 36), cor_titulo, 0.55), painel, 2,
        border_radius=18,
    )

    texto_pontos = fontes["valor"].render(
        f"PONTUAÇÃO FINAL  {estado_jogo['pontos']:06d}", True, COR_DESTAQUE
    )
    cena.blit(texto_pontos, texto_pontos.get_rect(center=(LARGURA_TELA // 2, painel.top + 42)))

    texto_recorde = fontes["texto"].render(
        f"Recorde: {estado_jogo['recorde']}  •  "
        f"{DIFICULDADES[estado_jogo['dificuldade']]['nome']}",
        True,
        COR_TEXTO,
    )
    cena.blit(texto_recorde, texto_recorde.get_rect(center=(LARGURA_TELA // 2, painel.top + 82)))

    if estado_jogo["modo_jogo"] == 2:
        placar_dupla = fontes["pequena"].render(
            f"P1: {estado_jogo['pontos_jogadores'][1]}   •   "
            f"P2: {estado_jogo['pontos_jogadores'][2]}   •   "
            f"TOTAL: {estado_jogo['pontos']}",
            True,
            COR_TEXTO_SUAVE,
        )
        cena.blit(
            placar_dupla,
            placar_dupla.get_rect(center=(LARGURA_TELA // 2, painel.top + 106)),
        )

    pygame.draw.line(
        cena, (70, 85, 120),
        (painel.left + 40, painel.top + 120), (painel.right - 40, painel.top + 120),
    )

    rotulo_ranking = fontes["rotulo"].render("RANKING — TOP 5", True, COR_TEXTO_SUAVE)
    cena.blit(rotulo_ranking, rotulo_ranking.get_rect(center=(LARGURA_TELA // 2, painel.top + 142)))

    cores_medalha = [COR_DESTAQUE, (200, 206, 218), (208, 142, 92)]
    destacado = False
    modo_ranking = "coop" if estado_jogo["modo_jogo"] == 2 else "solo"
    ranking_exibido = funcoes.filtrar_ranking_detalhado(
        estado_jogo["ranking_detalhado"],
        estado_jogo["dificuldade"],
        modo_ranking,
    )
    for posicao, entrada in enumerate(ranking_exibido, start=1):
        pontuacao = entrada["pontos"]
        y = painel.top + 162 + (posicao - 1) * 34

        # Destaca a linha da pontuação recém-conquistada.
        if not destacado and pontuacao == estado_jogo["pontos"]:
            linha = pygame.Rect(painel.left + 36, y - 4, painel.width - 72, 30)
            pygame.draw.rect(cena, (28, 40, 70), linha, border_radius=8)
            destacado = True

        cor_linha = cores_medalha[posicao - 1] if posicao <= 3 else COR_TEXTO
        marca_assistencia = "*" if entrada.get("assistencia") else ""
        texto_linha = fontes["ranking"].render(
            f"{posicao}º  {entrada['nome']:<3}  {pontuacao:>6}{marca_assistencia}",
            True,
            cor_linha,
        )
        cena.blit(texto_linha, texto_linha.get_rect(center=(LARGURA_TELA // 2, y + 10)))

    oferecer_assistencia = (
        estado_jogo["status"] == "derrota"
        and estado_jogo["preferencias"]["derrotas_consecutivas"]
        >= DERROTAS_PARA_OFERECER_ASSISTENCIA
    )
    if oferecer_assistencia:
        ajuda = fontes["rotulo"].render(
            "A ativa assistência: +1 vida e inimigos 15% mais lentos",
            True,
            COR_DESTAQUE,
        )
        cena.blit(
            ajuda,
            ajuda.get_rect(center=(LARGURA_TELA // 2, painel.bottom - 62)),
        )

    # Instruções piscando suavemente.
    alfa = int(170 + 85 * math.sin(estado_jogo["tick"] * 0.1))
    instrucoes = fontes["texto"].render(
        "T relatório  •  R reinicia  •  M menu  •  ESC sai", True, COR_TEXTO
    )
    instrucoes.set_alpha(alfa)
    cena.blit(instrucoes, instrucoes.get_rect(center=(LARGURA_TELA // 2, painel.bottom - 32)))


def desenhar_tutorial_tipo(estado_jogo, cena, recursos):
    """Explica uma ameaça quando ela aparece pela primeira vez."""
    tipo = estado_jogo["tutorial_atual"]
    if not tipo:
        return
    dados = GLOSSARIO[tipo]
    cor = (
        TIPOS_INVASORES[tipo]["cor"]
        if tipo in TIPOS_INVASORES
        else (255, 92, 190)
    )
    cena.blit(recursos["overlay_fim"], (0, 0))
    painel = pygame.Rect(190, 135, 900, 450)
    pygame.draw.rect(cena, (10, 18, 38), painel, border_radius=20)
    pygame.draw.rect(cena, cor, painel, 3, border_radius=20)

    sigla = recursos["fontes"]["titulo"].render(dados["sigla"], True, cor)
    cena.blit(sigla, sigla.get_rect(center=(painel.centerx, painel.top + 72)))
    nome = recursos["fontes"]["banner"].render(dados["nome"], True, COR_TEXTO)
    cena.blit(nome, nome.get_rect(center=(painel.centerx, painel.top + 145)))

    problema = recursos["fontes"]["texto"].render(
        dados["problema"], True, COR_TEXTO_SUAVE
    )
    cena.blit(problema, problema.get_rect(center=(painel.centerx, painel.top + 220)))
    rotulo_acao = recursos["fontes"]["rotulo"].render(
        "RESPOSTA DE MLOps", True, COR_DESTAQUE
    )
    cena.blit(rotulo_acao, rotulo_acao.get_rect(center=(painel.centerx, painel.top + 275)))
    acao = recursos["fontes"]["texto"].render(dados["acao"], True, COR_VITORIA)
    cena.blit(acao, acao.get_rect(center=(painel.centerx, painel.top + 320)))

    instrucao = recursos["fontes"]["ranking"].render(
        "ENTER ou ESPAÇO continua", True, COR_DESTAQUE
    )
    cena.blit(instrucao, instrucao.get_rect(center=(painel.centerx, painel.bottom - 48)))


def desenhar_relatorio(estado_jogo, cena, recursos):
    """Apresenta o debriefing educativo da última operação."""
    resumo = estado_jogo["relatorio"]
    if resumo is None:
        resumo = relatorios.criar_resumo(
            estado_jogo["metricas"],
            estado_jogo["tick"] / FPS,
            estado_jogo["dificuldade"],
            estado_jogo["modo_jogo"],
            estado_jogo["cenario"],
        )

    cena.fill((6, 9, 18))
    titulo = recursos["fontes"]["banner"].render(
        "RELATÓRIO DE OPERAÇÃO MLOps", True, COR_TEXTO
    )
    cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 72)))
    subtitulo = recursos["fontes"]["pequena"].render(
        f"{CENARIOS[estado_jogo['cenario']]['nome']}  •  "
        f"{DIFICULDADES[estado_jogo['dificuldade']]['nome']}  •  {resumo['modo']}",
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(subtitulo, subtitulo.get_rect(center=(LARGURA_TELA // 2, 112)))

    cards = [
        ("CONTENÇÃO", f"{resumo['contencao']:.0f}%", COR_VITORIA),
        ("PRECISÃO", f"{resumo['precisao']:.0f}%", COR_JOGADOR),
        ("COMBO MÁXIMO", f"x{resumo['combo_maximo']}", COR_DESTAQUE),
        (
            "TEMPO MÉDIO",
            f"{resumo['tempo_medio_resposta']:.1f}s",
            (198, 124, 255),
        ),
    ]
    for indice, (rotulo, valor, cor) in enumerate(cards):
        caixa = pygame.Rect(90 + indice * 280, 145, 245, 112)
        pygame.draw.rect(cena, (12, 22, 43), caixa, border_radius=14)
        pygame.draw.rect(cena, cor, caixa, 2, border_radius=14)
        texto_rotulo = recursos["fontes"]["rotulo"].render(rotulo, True, cor)
        texto_valor = recursos["fontes"]["banner"].render(valor, True, COR_TEXTO)
        cena.blit(texto_rotulo, texto_rotulo.get_rect(center=(caixa.centerx, caixa.top + 27)))
        cena.blit(texto_valor, texto_valor.get_rect(center=(caixa.centerx, caixa.top + 73)))

    painel = pygame.Rect(90, 290, 1100, 270)
    pygame.draw.rect(cena, (9, 16, 34), painel, border_radius=16)
    pygame.draw.rect(cena, (74, 93, 135), painel, 1, border_radius=16)
    detalhes = [
        f"Ameaças corrigidas: {resumo['destruidos']}",
        f"Escaparam: {resumo['escaparam']}   •   Colisões: {resumo['colisoes']}",
        f"Danos ao pipeline: {resumo['danos']}",
        f"Duração total: {resumo['duracao_segundos']} s",
    ]
    for indice, linha in enumerate(detalhes):
        texto = recursos["fontes"]["texto"].render(linha, True, COR_TEXTO)
        cena.blit(texto, (painel.left + 45, painel.top + 35 + indice * 48))

    tipos = resumo["destruidos_por_tipo"]
    for indice, (tipo, quantidade) in enumerate(tipos.items()):
        if indice >= 6:
            break
        dados = GLOSSARIO.get(tipo, {"sigla": "?", "nome": tipo})
        texto = recursos["fontes"]["pequena"].render(
            f"{dados['sigla']} {dados['nome']}: {quantidade}", True, COR_TEXTO_SUAVE
        )
        coluna = indice // 3
        linha = indice % 3
        cena.blit(texto, (painel.left + 600 + coluna * 230, painel.top + 40 + linha * 52))

    recomendacao = relatorios.recomendacao_mlops(resumo)
    dica = recursos["fontes"]["pequena"].render(
        "DICA: " + recomendacao, True, COR_DESTAQUE
    )
    cena.blit(dica, dica.get_rect(center=(LARGURA_TELA // 2, 600)))
    instrucao = recursos["fontes"]["ranking"].render(
        "T volta ao resultado  •  R reinicia  •  M menu", True, COR_TEXTO
    )
    cena.blit(instrucao, instrucao.get_rect(center=(LARGURA_TELA // 2, 665)))


def desenhar_nome(estado_jogo, cena, recursos):
    """Tela curta para registrar três letras no ranking."""
    titulo = recursos["fontes"]["banner"].render(
        "IDENTIFICAÇÃO DO OPERADOR", True, COR_TEXTO
    )
    cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 210)))
    texto = recursos["fontes"]["texto"].render(
        "Digite até 3 letras para aparecer no ranking:", True, COR_TEXTO_SUAVE
    )
    cena.blit(texto, texto.get_rect(center=(LARGURA_TELA // 2, 285)))
    nome = estado_jogo["preferencias"]["iniciais"] or "_"
    nome_render = recursos["fontes"]["titulo"].render(nome, True, COR_DESTAQUE)
    caixa = pygame.Rect(0, 0, 300, 120)
    caixa.center = (LARGURA_TELA // 2, 400)
    pygame.draw.rect(cena, (12, 22, 43), caixa, border_radius=16)
    pygame.draw.rect(cena, COR_DESTAQUE, caixa, 2, border_radius=16)
    cena.blit(nome_render, nome_render.get_rect(center=caixa.center))
    instrucao = recursos["fontes"]["ranking"].render(
        "ENTER confirma  •  BACKSPACE apaga", True, COR_TEXTO
    )
    cena.blit(instrucao, instrucao.get_rect(center=(LARGURA_TELA // 2, 515)))


def desenhar_introducao(estado_jogo, cena, recursos):
    """Explica a analogia entre as mecânicas e um pipeline de MLOps."""
    fontes = recursos["fontes"]

    if estado_jogo["pagina_introducao"] == 1:
        titulo = fontes["banner"].render("MLOps EM PALAVRAS SIMPLES", True, COR_TEXTO)
        cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 82)))
        subtitulo = fontes["texto"].render(
            "Machine Learning cria modelos; MLOps ajuda a cuidar deles depois da entrega.",
            True,
            COR_DESTAQUE,
        )
        cena.blit(subtitulo, subtitulo.get_rect(center=(LARGURA_TELA // 2, 132)))

        ideias = [
            (
                "1  MODELO",
                "É um programa que aprendeu padrões nos dados para fazer previsões.",
                COR_JOGADOR,
            ),
            (
                "2  PRODUÇÃO",
                "É quando pessoas ou sistemas começam a usar essas previsões de verdade.",
                (198, 124, 255),
            ),
            (
                "3  MLOps",
                "É o conjunto de práticas para testar, publicar, observar e corrigir o modelo.",
                COR_VITORIA,
            ),
        ]
        for indice, (nome, explicacao, cor) in enumerate(ideias):
            caixa = pygame.Rect(150, 185 + indice * 125, 980, 98)
            pygame.draw.rect(cena, (10, 18, 38), caixa, border_radius=16)
            pygame.draw.rect(cena, cor, caixa, 2, border_radius=16)
            nome_render = fontes["ranking"].render(nome, True, cor)
            texto_render = fontes["pequena"].render(explicacao, True, COR_TEXTO)
            cena.blit(nome_render, (caixa.left + 30, caixa.top + 18))
            cena.blit(texto_render, (caixa.left + 30, caixa.top + 57))

        resumo = fontes["texto"].render(
            "No jogo, você é a equipe que monitora o modelo e responde aos problemas.",
            True,
            COR_TEXTO_SUAVE,
        )
        cena.blit(resumo, resumo.get_rect(center=(LARGURA_TELA // 2, 590)))
        instrucao = fontes["ranking"].render(
            "ENTER ou → abre as ameaças  •  M pula para o menu  •  PÁGINA 1/2",
            True,
            COR_DESTAQUE,
        )
        cena.blit(instrucao, instrucao.get_rect(center=(LARGURA_TELA // 2, 660)))
        return

    titulo = fontes["banner"].render("MISSÃO: DEFENDER O PIPELINE", True, COR_TEXTO)
    cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 70)))
    subtitulo = fontes["texto"].render(
        "MLOps mantém modelos de Machine Learning confiáveis em produção.",
        True,
        COR_DESTAQUE,
    )
    cena.blit(subtitulo, subtitulo.get_rect(center=(LARGURA_TELA // 2, 120)))

    etapas = [
        ("1  DADOS", "Entram no sistema", COR_JOGADOR),
        ("2  MODELO", "Gera previsões", (198, 124, 255)),
        ("3  MONITORAMENTO", "Detecta problemas", COR_DESTAQUE),
        ("4  GUARDIÕES", "Aplicam correções", COR_VITORIA),
    ]
    for indice, (nome, descricao, cor) in enumerate(etapas):
        caixa = pygame.Rect(90 + indice * 285, 158, 245, 92)
        pygame.draw.rect(cena, (11, 20, 40), caixa, border_radius=12)
        pygame.draw.rect(cena, cor, caixa, 2, border_radius=12)
        nome_render = fontes["ranking"].render(nome, True, cor)
        desc_render = fontes["pequena"].render(descricao, True, COR_TEXTO_SUAVE)
        cena.blit(nome_render, nome_render.get_rect(center=(caixa.centerx, caixa.top + 31)))
        cena.blit(desc_render, desc_render.get_rect(center=(caixa.centerx, caixa.top + 65)))
        if indice < len(etapas) - 1:
            pygame.draw.polygon(
                cena,
                COR_TEXTO_SUAVE,
                [(caixa.right + 23, caixa.centery), (caixa.right + 10, caixa.centery - 7), (caixa.right + 10, caixa.centery + 7)],
            )

    painel = pygame.Rect(90, 282, 1100, 282)
    pygame.draw.rect(cena, (9, 16, 34), painel, border_radius=16)
    pygame.draw.rect(cena, (74, 93, 135), painel, 1, border_radius=16)
    rotulo = fontes["ranking"].render(
        "AS AMEAÇAS REPRESENTAM PROBLEMAS REAIS DE MLOps", True, COR_TEXTO
    )
    cena.blit(rotulo, rotulo.get_rect(center=(painel.centerx, painel.top + 32)))

    explicacoes = [
        ("data_drift", "DD", "Data Drift — o comportamento dos dados mudou"),
        ("outlier_batch", "OB", "Outlier Batch — lote com valores fora do padrão"),
        ("schema_break", "SB", "Schema Break — colunas ou formato foram alterados"),
        ("latency_spike", "LS", "Latency Spike — o sistema ficou lento para responder"),
        ("corrupted_feature", "CF", "Corrupted Feature — um atributo chegou corrompido"),
    ]
    for indice, (tipo, sigla, explicacao) in enumerate(explicacoes):
        coluna = 0 if indice < 3 else 1
        linha = indice if indice < 3 else indice - 3
        x = painel.left + 42 + coluna * 545
        y = painel.top + 76 + linha * 55
        cor = TIPOS_INVASORES[tipo]["cor"]
        sigla_render = fontes["ranking"].render(sigla, True, cor)
        texto_render = fontes["pequena"].render(explicacao, True, COR_TEXTO_SUAVE)
        cena.blit(sigla_render, (x, y))
        cena.blit(texto_render, (x + 48, y + 5))

    bonus = fontes["pequena"].render(
        "RETRAINING BOOST — representa treinar novamente o modelo com dados recentes",
        True,
        COR_DESTAQUE,
    )
    cena.blit(bonus, bonus.get_rect(center=(painel.centerx, painel.bottom - 48)))

    objetivo = fontes["texto"].render(
        "Sua missão: detectar, corrigir e impedir que falhas cheguem à produção.",
        True,
        COR_TEXTO,
    )
    cena.blit(objetivo, objetivo.get_rect(center=(LARGURA_TELA // 2, 608)))

    instrucao = fontes["ranking"].render(
        "ENTER abre o menu  •  ← volta  •  I reabre depois  •  PÁGINA 2/2",
        True,
        COR_DESTAQUE,
    )
    cena.blit(instrucao, instrucao.get_rect(center=(LARGURA_TELA // 2, 666)))


def desenhar_menu(estado_jogo, cena, recursos):
    """Desenha a seleção inicial entre campanha solo e cooperação local."""
    fontes = recursos["fontes"]

    titulo = fontes["titulo"].render("DRIFT INVADERS", True, COR_TEXTO)
    cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 105)))
    subtitulo = fontes["texto"].render(
        "THE PIPELINE DEFENSE", True, COR_DESTAQUE
    )
    cena.blit(subtitulo, subtitulo.get_rect(center=(LARGURA_TELA // 2, 158)))

    chamada = fontes["pequena"].render(
        "Defenda o pipeline, elimine anomalias e sobreviva às 5 ondas.",
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(chamada, chamada.get_rect(center=(LARGURA_TELA // 2, 202)))

    opcoes = [
        (1, 250, "1 JOGADOR", "A/D ou setas", "SEGURE ESPAÇO", COR_JOGADOR),
        (2, 670, "2 JOGADORES — COOP LOCAL", "P1: A/D + ESPAÇO", "P2: setas + ENTER/SHIFT", COR_JOGADOR_2),
    ]
    for numero, x, nome, controle_1, controle_2, cor in opcoes:
        cartao = pygame.Rect(x, 230, 360, 250)
        fundo = pygame.Surface(cartao.size, pygame.SRCALPHA)
        fundo.fill((10, 18, 38, 220))
        cena.blit(fundo, cartao.topleft)
        pygame.draw.rect(cena, cor, cartao, 2, border_radius=18)

        tecla = fontes["banner"].render(str(numero), True, cor)
        cena.blit(tecla, tecla.get_rect(center=(cartao.centerx, cartao.top + 58)))
        nome_render = fontes["ranking"].render(nome, True, COR_TEXTO)
        cena.blit(nome_render, nome_render.get_rect(center=(cartao.centerx, cartao.top + 116)))

        for indice, texto_controle in enumerate((controle_1, controle_2)):
            texto = fontes["pequena"].render(texto_controle, True, COR_TEXTO_SUAVE)
            cena.blit(
                texto,
                texto.get_rect(center=(cartao.centerx, cartao.top + 162 + indice * 30)),
            )

        acao = fontes["rotulo"].render(
            f"PRESSIONE {numero}", True, cor
        )
        cena.blit(acao, acao.get_rect(center=(cartao.centerx, cartao.bottom - 30)))

    rotulo_dificuldade = fontes["rotulo"].render(
        "DIFICULDADE — F / N / D", True, COR_TEXTO_SUAVE
    )
    cena.blit(
        rotulo_dificuldade,
        rotulo_dificuldade.get_rect(center=(LARGURA_TELA // 2, 505)),
    )

    posicoes_dificuldade = {"facil": 430, "normal": 640, "dificil": 850}
    teclas_dificuldade = {"facil": "F", "normal": "N", "dificil": "D"}
    for chave, x in posicoes_dificuldade.items():
        selecionada = estado_jogo["dificuldade"] == chave
        cor = COR_DESTAQUE if selecionada else COR_TEXTO_SUAVE
        caixa = pygame.Rect(0, 0, 180, 52)
        caixa.center = (x, 548)
        pygame.draw.rect(cena, (13, 22, 43), caixa, border_radius=10)
        pygame.draw.rect(cena, cor, caixa, 2 if selecionada else 1, border_radius=10)
        texto = fontes["ranking"].render(
            f"{teclas_dificuldade[chave]}  {DIFICULDADES[chave]['nome']}", True, cor
        )
        cena.blit(texto, texto.get_rect(center=caixa.center))

    descricao = fontes["pequena"].render(
        DIFICULDADES[estado_jogo["dificuldade"]]["descricao"],
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(descricao, descricao.get_rect(center=(LARGURA_TELA // 2, 590)))

    linha_cenario = fontes["rotulo"].render(
        f"C cenário: {CENARIOS[estado_jogo['cenario']]['nome']}  •  "
        f"TAB operador: {estado_jogo['preferencias']['iniciais']}",
        True,
        COR_DESTAQUE,
    )
    cena.blit(linha_cenario, linha_cenario.get_rect(center=(LARGURA_TELA // 2, 617)))

    nomes_volume = {0: "MUDO", 1: "NORMAL", 2: "ALTO"}
    efeitos = "REDUZIDOS" if estado_jogo["preferencias"]["efeitos_reduzidos"] else "COMPLETOS"
    contraste = "ALTO" if estado_jogo["preferencias"]["alto_contraste"] else "PADRÃO"
    rodape = fontes["pequena"].render(
        f"V volume: {nomes_volume[estado_jogo['preferencias']['nivel_volume']]}  •  "
        f"E efeitos: {efeitos}  •  H contraste: {contraste}  •  I explica MLOps",
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(rodape, rodape.get_rect(center=(LARGURA_TELA // 2, 650)))

    if (
        estado_jogo["preferencias"]["derrotas_consecutivas"]
        >= DERROTAS_PARA_OFERECER_ASSISTENCIA
    ):
        ativa = estado_jogo["preferencias"]["assistencia"]
        texto_ajuda = fontes["rotulo"].render(
            f"A assistência: {'ATIVA' if ativa else 'DISPONÍVEL'} (+1 vida, -15% velocidade)",
            True,
            COR_VITORIA if ativa else COR_DESTAQUE,
        )
        cena.blit(texto_ajuda, texto_ajuda.get_rect(center=(LARGURA_TELA // 2, 681)))


def desenhar_pausa(cena, recursos):
    """Cobre a partida com uma mensagem sem alterar o estado do jogo."""
    cena.blit(recursos["overlay_fim"], (0, 0))
    titulo = recursos["fontes"]["titulo"].render("PAUSADO", True, COR_DESTAQUE)
    cena.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 255)))
    texto = recursos["fontes"]["texto"].render(
        "Pressione P para continuar", True, COR_TEXTO
    )
    cena.blit(texto, texto.get_rect(center=(LARGURA_TELA // 2, 340)))
    dificuldade = recursos["fontes"]["ranking"].render(
        "F Fácil  •  N Normal  •  D Difícil", True, COR_DESTAQUE
    )
    cena.blit(
        dificuldade,
        dificuldade.get_rect(center=(LARGURA_TELA // 2, 405)),
    )
    acessibilidade = recursos["fontes"]["pequena"].render(
        "V altera volume  •  E reduz efeitos  •  H ativa alto contraste",
        True,
        COR_TEXTO_SUAVE,
    )
    cena.blit(
        acessibilidade,
        acessibilidade.get_rect(center=(LARGURA_TELA // 2, 455)),
    )


def renderizar_projecao(estado_jogo, recursos):
    """Renderiza o estado atual sem alterar os dados do jogo."""
    cena = recursos["cena"]

    # Cenário de fundo.
    cena.blit(recursos["fundo"], (0, 0))
    tick_visual = (
        0 if estado_jogo["preferencias"]["efeitos_reduzidos"] else estado_jogo["tick"]
    )
    sprites.desenhar_estrelas(cena, recursos["estrelas"], tick_visual)
    sprites.desenhar_zona_critica(
        cena, recursos["listras_zona"], tick_visual,
        LIMITE_ZONA_CRITICA, ALTURA_ZONA_CRITICA,
    )

    if estado_jogo["status"] == "introducao":
        cena.blit(recursos["vinheta"], (0, 0))
        desenhar_introducao(estado_jogo, cena, recursos)
        recursos["tela"].blit(cena, (0, 0))
        pygame.display.flip()
        return

    if estado_jogo["status"] == "nome":
        cena.blit(recursos["vinheta"], (0, 0))
        desenhar_nome(estado_jogo, cena, recursos)
        recursos["tela"].blit(cena, (0, 0))
        pygame.display.flip()
        return

    if estado_jogo["status"] == "menu":
        cena.blit(recursos["vinheta"], (0, 0))
        desenhar_menu(estado_jogo, cena, recursos)
        recursos["tela"].blit(cena, (0, 0))
        pygame.display.flip()
        return

    # Entidades, efeitos e acabamento.
    desenhar_entidades(estado_jogo, cena, recursos)
    sprites.desenhar_efeitos(cena, estado_jogo["efeitos"])
    cena.blit(recursos["vinheta"], (0, 0))
    desenhar_hud(estado_jogo, cena, recursos)

    if estado_jogo["status"] == "jogando":
        desenhar_indicador_bonus(estado_jogo, cena, recursos)

        if estado_jogo["preparacao_onda"] > 0:
            desenhar_banner_onda(estado_jogo, cena, recursos)

        if estado_jogo["timer_mensagem_dano"] > 0:
            mensagem = recursos["fontes"]["alerta"].render(
                "-1 VIDA  •  ESCUDO ATIVO", True, COR_ZONA_CRITICA
            )
            mensagem.set_alpha(
                min(255, estado_jogo["timer_mensagem_dano"] * 7)
            )
            cena.blit(
                mensagem,
                mensagem.get_rect(center=(LARGURA_TELA // 2, 410)),
            )

    # Clarão vermelho ao perder vida.
    if estado_jogo["timer_dano"] > 0:
        intensidade_flash = (
            35 if estado_jogo["preferencias"]["efeitos_reduzidos"] else 90
        )
        recursos["flash_dano"].set_alpha(
            int(intensidade_flash * estado_jogo["timer_dano"] / 20)
        )
        cena.blit(recursos["flash_dano"], (0, 0))

    if estado_jogo["status"] in ("vitoria", "derrota"):
        desenhar_tela_final(estado_jogo, cena, recursos)
    elif estado_jogo["status"] == "pausado":
        desenhar_pausa(cena, recursos)
    elif estado_jogo["status"] == "tutorial_tipo":
        desenhar_tutorial_tipo(estado_jogo, cena, recursos)
    elif estado_jogo["status"] == "relatorio":
        desenhar_relatorio(estado_jogo, cena, recursos)

    # Tremor de tela: a cena pronta é desenhada com um pequeno deslocamento.
    tela = recursos["tela"]
    deslocamento_x = deslocamento_y = 0
    if (
        estado_jogo["tremor"] > 0
        and not estado_jogo["preferencias"]["efeitos_reduzidos"]
    ):
        intensidade = max(1, estado_jogo["tremor"] // 4)
        deslocamento_x = random.randint(-intensidade, intensidade)
        deslocamento_y = random.randint(-intensidade, intensidade)
        tela.fill(PRETO)

    tela.blit(cena, (deslocamento_x, deslocamento_y))
    pygame.display.flip()


def executar_jogo():
    """Inicializa e orquestra as etapas do laço principal do jogo."""
    recursos = inicializar_subsistema()
    configuracoes_salvas = carregar_configuracoes(CAMINHO_CONFIGURACOES)
    dificuldade_salva = configuracoes_salvas.pop("dificuldade", "normal")
    cenario_salvo = configuracoes_salvas.pop("cenario", "operacao_completa")
    estado_jogo = construir_estado_inicial(
        dificuldade=dificuldade_salva,
        preferencias=configuracoes_salvas,
        mostrar_introducao=True,
        cenario=cenario_salvo,
    )

    # Executa as fases do jogo enquanto a flag de estado estiver ativa.
    while estado_jogo["rodando"]:
        capturar_inputs(estado_jogo, recursos)

        # Seleções do menu e reinícios reconstroem todo o estado da partida.
        if estado_jogo["reiniciar_modo"] is not None:
            modo = estado_jogo["reiniciar_modo"]
            estado_jogo = construir_estado_inicial(
                modo if modo in (1, 2) else None,
                estado_jogo["dificuldade"],
                estado_jogo["preferencias"].copy(),
                cenario=estado_jogo["cenario"],
            )
            continue

        if estado_jogo["status"] == "jogando":
            if estado_jogo["preparacao_onda"] > 0:
                atualizar_cinematica(estado_jogo, recursos)
            else:
                gerar_invasores(estado_jogo)
                if estado_jogo["status"] == "jogando":
                    atualizar_ataque_chefe(estado_jogo)
                    gerar_bonus(estado_jogo)
                    atualizar_cinematica(estado_jogo, recursos)
                    atualizar_alerta_perigo(estado_jogo, recursos)
                    verificar_colisoes(estado_jogo, recursos)
                    atualizar_regras(estado_jogo, recursos)
                    if estado_jogo["status"] in ("vitoria", "derrota"):
                        finalizar_partida(estado_jogo)
        elif estado_jogo["status"] in ("vitoria", "derrota"):
            finalizar_partida(estado_jogo)

        atualizar_visuais(estado_jogo, recursos)
        renderizar_projecao(estado_jogo, recursos)
        recursos["relogio"].tick(FPS)

    configuracoes = {
        **estado_jogo["preferencias"],
        "dificuldade": estado_jogo["dificuldade"],
        "cenario": estado_jogo["cenario"],
    }
    salvar_configuracoes(CAMINHO_CONFIGURACOES, configuracoes)

    # Encerra os subsistemas e o processo de forma graciosa.
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    executar_jogo()
