"""Testes das funções de lógica e de persistência do jogo.

Nenhum teste abre janela do Pygame: as funções recebem e devolvem
dicionários e listas, conforme planejado na proposta.
"""

from src.funcoes import (
    calcular_pontos,
    tomar_dano,
    jogador_perdeu,
    limitar_valor,
    verificar_colisao,
    expandir_retangulo,
    obter_config_onda,
    calcular_dano_protegido,
    calcular_posicao_lane,
    criar_jogador,
    criar_tiro,
    criar_tiros_do_jogador,
    criar_invasor,
    criar_bonus,
    mover_tiros,
    mover_invasores,
    mover_bonus,
    coletar_bonus,
    processar_tiros_acertando,
    processar_tiros_acertando_por_jogador,
    remover_invasores_na_zona_critica,
    colisoes_com_jogador,
    onda_finalizada,
    eh_ultima_onda,
    atualizar_recorde,
    atualizar_ranking,
    criar_efeito_explosao,
    atualizar_efeitos,
    atualizar_ranking_detalhado,
    filtrar_ranking_detalhado,
    criar_chefe,
    mover_chefe,
    processar_tiros_no_chefe,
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
from src.jogo import (
    construir_estado_inicial,
    disparar_jogador,
    atualizar_cinematica,
    atualizar_regras,
    verificar_colisoes,
)
import pygame
from src import relatorios
from src.conteudo_mlops import CENARIOS, proximo_cenario


# ---------------------------------------------------------------------------
# Pontuação, dano e limites
# ---------------------------------------------------------------------------


def test_estado_inicial_sem_modo_abre_menu():
    """A aplicação deve começar no menu antes de criar a campanha."""
    estado = construir_estado_inicial()

    assert estado["status"] == "menu"
    assert estado["jogadores"] == []


def test_estado_inicial_pode_exibir_explicacao_de_mlops():
    """A primeira execução deve poder começar pela introdução temática."""
    estado = construir_estado_inicial(mostrar_introducao=True)

    assert estado["status"] == "introducao"
    assert estado["jogadores"] == []


def test_cenarios_possuem_descricao_e_cinco_ondas_quando_personalizados():
    """Cada campanha temática deve continuar usando as cinco ondas do trabalho."""
    for dados in CENARIOS.values():
        assert dados["descricao"]
        if dados["tipos_por_onda"] is not None:
            assert len(dados["tipos_por_onda"]) == 5


def test_proximo_cenario_percorre_e_reinicia_lista():
    """A seleção de cenários deve funcionar como uma lista circular."""
    atual = "operacao_completa"
    visitados = []
    for _ in range(len(CENARIOS)):
        visitados.append(atual)
        atual = proximo_cenario(atual)

    assert set(visitados) == set(CENARIOS)
    assert atual == "operacao_completa"


def test_estado_inicial_multiplayer_cria_dupla_e_placares():
    """Selecionar 2 deve preparar dois jogadores e dois placares."""
    estado = construir_estado_inicial(2)

    assert estado["status"] == "jogando"
    assert len(estado["jogadores"]) == 2
    assert estado["pontos_jogadores"] == {1: 0, 2: 0}
    assert estado["vidas"] == 4
    assert estado["preparacao_onda"] == 120


def test_dificuldades_alteram_vidas_tiro_e_ritmo():
    """Fácil deve oferecer mais recursos e intervalo que difícil."""
    facil = construir_estado_inicial(1, "facil")
    dificil = construir_estado_inicial(1, "dificil")

    assert facil["vidas"] == 5
    assert dificil["vidas"] == 3
    assert facil["jogadores"][0]["largura_tiro"] == 9
    assert dificil["jogadores"][0]["largura_tiro"] == 5
    assert facil["config_onda"]["intervalo"] > dificil["config_onda"]["intervalo"]


def test_assistencia_concede_vida_e_reduz_velocidade():
    """A assistência transparente deve aplicar exatamente os dois benefícios."""
    normal = construir_estado_inicial(1, "normal")
    assistido = construir_estado_inicial(
        1, "normal", {"assistencia": True}
    )

    assert assistido["vidas"] == normal["vidas"] + 1
    assert (
        assistido["config_onda"]["multiplicador_velocidade"]
        < normal["config_onda"]["multiplicador_velocidade"]
    )


def test_calcular_pontos():
    """Deve somar corretamente os pontos atuais com os pontos ganhos."""
    assert calcular_pontos(10, 5) == 15


def test_tomar_dano():
    """Deve reduzir a vida atual conforme o dano recebido."""
    assert tomar_dano(3, 1) == 2


def test_jogador_perdeu_com_zero_vidas():
    """Deve indicar derrota quando o total de vidas chega a zero."""
    assert jogador_perdeu(0) is True


def test_jogador_nao_perdeu_com_vidas():
    """Nao deve indicar derrota quando o jogador ainda tem vidas."""
    assert jogador_perdeu(3) is False


def test_limitar_valor_abaixo_do_minimo():
    """Deve retornar o limite minimo quando o valor informado for menor."""
    assert limitar_valor(-5, 0, 100) == 0


def test_limitar_valor_acima_do_maximo():
    """Deve retornar o limite maximo quando o valor informado for maior."""
    assert limitar_valor(150, 0, 100) == 100


def test_limitar_valor_dentro_do_intervalo():
    """Deve manter o valor original quando ele ja estiver no intervalo."""
    assert limitar_valor(50, 0, 100) == 50


# ---------------------------------------------------------------------------
# Colisão retangular
# ---------------------------------------------------------------------------


def test_verificar_colisao_detecta_sobreposicao():
    """Deve detectar colisao quando os retangulos se sobrepoem."""
    ret_1 = {"x": 0, "y": 0, "largura": 10, "altura": 10}
    ret_2 = {"x": 5, "y": 5, "largura": 10, "altura": 10}

    assert verificar_colisao(ret_1, ret_2) is True


def test_verificar_colisao_sem_sobreposicao():
    """Nao deve detectar colisao quando os retangulos estao afastados."""
    ret_1 = {"x": 0, "y": 0, "largura": 10, "altura": 10}
    ret_2 = {"x": 50, "y": 50, "largura": 10, "altura": 10}

    assert verificar_colisao(ret_1, ret_2) is False


def test_expandir_retangulo_cria_margem_de_assistencia():
    """A área assistida cresce igualmente para todos os lados."""
    retangulo = {"x": 10, "y": 20, "largura": 5, "altura": 10}

    assert expandir_retangulo(retangulo, 3) == {
        "x": 7, "y": 17, "largura": 11, "altura": 16
    }


def test_dano_simultaneo_remove_no_maximo_uma_vida():
    """Vários impactos no mesmo quadro não podem encerrar a partida de uma vez."""
    dano, protecao = calcular_dano_protegido(4, 0)

    assert dano == 1
    assert protecao == 90


def test_invulnerabilidade_bloqueia_novo_dano():
    """Durante o escudo, impactos são consumidos sem retirar outra vida."""
    assert calcular_dano_protegido(2, 45) == (0, 45)


def test_lanes_distribuem_spawns_na_tela():
    """A primeira e a última faixa devem permanecer dentro dos limites."""
    primeira = calcular_posicao_lane(0, 9, 48)
    ultima = calcular_posicao_lane(8, 9, 48)

    assert 0 <= primeira < ultima
    assert ultima + 48 <= 1280


def test_configuracao_de_onda_preserva_tipos_e_aplica_nivel():
    """O nível muda números sem remover a progressão de tipos."""
    facil = obter_config_onda(5, "facil")
    dificil = obter_config_onda(5, "dificil")

    assert facil["tipos"] == dificil["tipos"]
    assert facil["intervalo"] > dificil["intervalo"]
    assert facil["velocidade_extra"] < dificil["velocidade_extra"]


def test_campanha_avanca_diretamente_ate_o_chefe_e_a_vitoria():
    """As ondas devem avançar sem quiz até o chefe e a vitória."""
    estado = construir_estado_inicial(1, "normal")
    recursos = {"sons": {}}

    for _ in range(4):
        estado["spawn_restantes"] = 0
        estado["invasores"] = []
        atualizar_regras(estado, recursos)

    estado["spawn_restantes"] = 0
    estado["invasores"] = []
    atualizar_regras(estado, recursos)
    assert estado["chefe"] is not None

    estado["chefe"]["vida"] = 1
    estado["tiros"] = [
        {
            "x": estado["chefe"]["x"] + 10,
            "y": estado["chefe"]["y"] + 10,
            "largura": 8,
            "altura": 14,
            "jogador": 1,
        }
    ]
    verificar_colisoes(estado, recursos)
    estado["invasores"] = []
    atualizar_regras(estado, recursos)

    assert estado["onda"] == 5
    assert estado["status"] == "vitoria"


# ---------------------------------------------------------------------------
# Criação de entidades
# ---------------------------------------------------------------------------


def test_criar_jogador_tem_chaves_esperadas():
    """O jogador deve nascer com posicao, vidas e recarga de tiro."""
    jogador = criar_jogador()
    chaves_esperadas = {
        "x",
        "y",
        "largura",
        "altura",
        "velocidade",
        "vidas",
        "cooldown_tiro",
        "tiro_triplo",
    }

    assert chaves_esperadas.issubset(jogador.keys())
    assert jogador["vidas"] == 3
    assert jogador["tiro_triplo"] == 0


def test_criar_dois_jogadores_em_posicoes_e_cores_diferentes():
    """O modo local deve criar Guardiões distinguíveis e separados."""
    jogador_1 = criar_jogador(1, 2)
    jogador_2 = criar_jogador(2, 2)

    assert jogador_1["id"] == 1
    assert jogador_2["id"] == 2
    assert jogador_1["x"] < jogador_2["x"]
    assert jogador_1["cor"] != jogador_2["cor"]


def test_criar_tiro_centralizado_no_jogador():
    """O tiro deve nascer no centro horizontal do jogador."""
    jogador = {"x": 100, "y": 500, "largura": 48, "altura": 24}
    tiro = criar_tiro(jogador)

    assert tiro["x"] == 100 + 48 // 2 - 2
    assert tiro["y"] < jogador["y"]


def test_criar_tiro_registra_jogador_autor():
    """Cada tiro deve guardar quem receberá os pontos do acerto."""
    jogador = criar_jogador(2, 2)

    assert criar_tiro(jogador)["jogador"] == 2


def test_disparo_respeita_largura_e_cooldown_da_dificuldade():
    """O disparo usa a configuração selecionada e não ignora a recarga."""
    estado = construir_estado_inicial(1, "facil")
    estado["preparacao_onda"] = 0
    jogador = estado["jogadores"][0]
    recursos = {"sons": {}}

    assert disparar_jogador(estado, jogador, recursos) is True
    assert estado["tiros"][0]["largura"] == 9
    assert jogador["cooldown_tiro"] == 12
    assert disparar_jogador(estado, jogador, recursos) is False


def test_tecla_segurada_dispara_automaticamente(monkeypatch):
    """A leitura contínua deve atirar sem depender de novos eventos KEYDOWN."""
    class TeclasPressionadas:
        def __getitem__(self, tecla):
            return tecla == pygame.K_SPACE

    monkeypatch.setattr(pygame.key, "get_pressed", lambda: TeclasPressionadas())
    estado = construir_estado_inicial(1, "normal")
    estado["preparacao_onda"] = 0

    atualizar_cinematica(estado, {"sons": {}})

    assert len(estado["tiros"]) == 1
    assert estado["jogadores"][0]["cooldown_tiro"] > 0


def test_criar_invasor_tem_chaves_esperadas():
    """O invasor deve nascer com as chaves usadas pelo jogo."""
    invasor = criar_invasor("data_drift", 200)
    chaves_esperadas = {
        "tipo",
        "sigla",
        "cor",
        "x",
        "y",
        "largura",
        "altura",
        "velocidade",
        "pontos",
    }

    assert chaves_esperadas.issubset(invasor.keys())
    assert invasor["x"] == 200
    assert invasor["y"] < 0


def test_criar_invasor_aplica_velocidade_extra():
    """O bonus de velocidade da onda deve ser somado a velocidade base."""
    invasor_base = criar_invasor("data_drift", 0)
    invasor_rapido = criar_invasor("data_drift", 0, velocidade_extra=1.5)

    assert invasor_rapido["velocidade"] == invasor_base["velocidade"] + 1.5


def test_criar_tiros_simples_sem_bonus():
    """Sem o bonus ativo, o disparo deve gerar apenas um tiro central."""
    jogador = criar_jogador()

    tiros = criar_tiros_do_jogador(jogador)

    assert len(tiros) == 1


def test_criar_tiros_triplos_com_bonus():
    """Com o bonus ativo, o disparo deve gerar tres tiros (centro + asas)."""
    jogador = criar_jogador()
    jogador["tiro_triplo"] = 100

    tiros = criar_tiros_do_jogador(jogador)

    assert len(tiros) == 3
    posicoes = sorted(tiro["x"] for tiro in tiros)
    assert posicoes[0] < posicoes[1] < posicoes[2]
    # Todos os tiros nascem dentro da largura da nave.
    for tiro in tiros:
        assert jogador["x"] - 2 <= tiro["x"] <= jogador["x"] + jogador["largura"]


def test_criar_bonus_tem_chaves_esperadas():
    """O chip de bonus deve nascer acima da tela com as chaves usadas no jogo."""
    bonus = criar_bonus(300)
    chaves_esperadas = {"tipo", "x", "y", "largura", "altura", "velocidade"}

    assert chaves_esperadas.issubset(bonus.keys())
    assert bonus["tipo"] == "tiro_triplo"
    assert bonus["x"] == 300
    assert bonus["y"] < 0


def test_criar_bonus_aceita_novos_tipos_tematicos():
    """Data Validator e Auto-Scaling usam a mesma entidade simples do chip."""
    assert criar_bonus(10, "data_validator")["tipo"] == "data_validator"
    assert criar_bonus(20, "auto_scaling")["tipo"] == "auto_scaling"


# ---------------------------------------------------------------------------
# Movimentação
# ---------------------------------------------------------------------------


def test_mover_tiros_diminui_y():
    """A movimentacao dos tiros deve reduzir a coordenada y."""
    tiros = [{"x": 10, "y": 100, "largura": 4, "altura": 10, "velocidade": 10}]
    tiros = mover_tiros(tiros)

    assert tiros[0]["y"] == 90


def test_mover_tiros_remove_fora_da_tela():
    """Tiros que sairam por cima da tela devem ser descartados."""
    tiros = [{"x": 10, "y": -5, "largura": 4, "altura": 10, "velocidade": 10}]
    tiros = mover_tiros(tiros)

    assert tiros == []


def test_mover_invasores_aumenta_y():
    """A movimentacao dos invasores deve aumentar a coordenada y."""
    invasores = [criar_invasor("data_drift", 100)]
    posicao_inicial = invasores[0]["y"]

    mover_invasores(invasores)

    assert invasores[0]["y"] == posicao_inicial + invasores[0]["velocidade"]


def test_mover_bonus_aumenta_y():
    """O chip de bonus deve cair em direcao a base da tela."""
    lista_bonus = [criar_bonus(100)]
    posicao_inicial = lista_bonus[0]["y"]

    lista_bonus = mover_bonus(lista_bonus)

    assert lista_bonus[0]["y"] == posicao_inicial + lista_bonus[0]["velocidade"]


def test_mover_bonus_remove_fora_da_tela():
    """Chips que sairam pela base da tela devem ser descartados."""
    bonus = criar_bonus(100)
    bonus["y"] = 100000

    assert mover_bonus([bonus]) == []


def test_coletar_bonus_em_contato():
    """O chip sobre o jogador deve ser coletado e removido da lista."""
    jogador = criar_jogador()
    bonus = criar_bonus(jogador["x"])
    bonus["y"] = jogador["y"]
    lista_bonus = [bonus]

    coletados = coletar_bonus(jogador, lista_bonus)

    assert coletados == [bonus]
    assert lista_bonus == []


def test_coletar_bonus_sem_contato():
    """Chips longe do jogador devem permanecer na lista."""
    jogador = criar_jogador()
    bonus = criar_bonus(0)
    bonus["y"] = 0
    lista_bonus = [bonus]

    coletados = coletar_bonus(jogador, lista_bonus)

    assert coletados == []
    assert len(lista_bonus) == 1


# ---------------------------------------------------------------------------
# Regras de colisão do jogo
# ---------------------------------------------------------------------------


def test_processar_tiros_acertando_soma_pontos_e_remove():
    """Tiro que acerta invasor deve somar pontos e remover os dois."""
    invasor = criar_invasor("data_drift", 100)
    invasor["y"] = 100
    tiro = {"x": 105, "y": 105, "largura": 4, "altura": 10, "velocidade": 10}

    tiros = [tiro]
    invasores = [invasor]
    pontos, destruidos = processar_tiros_acertando(tiros, invasores)

    assert pontos == invasor["pontos"]
    assert destruidos == [invasor]
    assert tiros == []
    assert invasores == []


def test_processar_tiros_sem_colisao_nao_pontua():
    """Sem colisao, nada deve ser removido nem pontuado."""
    invasor = criar_invasor("data_drift", 100)
    invasor["y"] = 100
    tiro = {"x": 500, "y": 500, "largura": 4, "altura": 10, "velocidade": 10}

    tiros = [tiro]
    invasores = [invasor]
    pontos, destruidos = processar_tiros_acertando(tiros, invasores)

    assert pontos == 0
    assert destruidos == []
    assert len(tiros) == 1
    assert len(invasores) == 1


def test_processar_tiros_separa_pontos_por_jogador():
    """No cooperativo, cada invasor pontua para quem disparou."""
    invasor_1 = criar_invasor("data_drift", 100)
    invasor_2 = criar_invasor("schema_break", 300)
    invasor_1["y"] = invasor_2["y"] = 100
    tiros = [
        {"x": 105, "y": 105, "largura": 5, "altura": 14, "jogador": 1},
        {"x": 305, "y": 105, "largura": 5, "altura": 14, "jogador": 2},
    ]
    invasores = [invasor_1, invasor_2]

    pontos, destruidos = processar_tiros_acertando_por_jogador(tiros, invasores)

    assert pontos == {1: 10, 2: 20}
    assert destruidos == [invasor_1, invasor_2]
    assert tiros == []
    assert invasores == []


def test_margem_de_acerto_aceita_tiro_muito_proximo():
    """A assistência deve acertar um alvo separado por poucos pixels."""
    invasor = criar_invasor("data_drift", 100)
    invasor["y"] = 100
    tiro = {
        "x": 92, "y": 105, "largura": 5, "altura": 14, "jogador": 1
    }
    tiros = [tiro]
    invasores = [invasor]

    pontos, _ = processar_tiros_acertando_por_jogador(
        tiros, invasores, margem_acerto=4
    )

    assert pontos == {1: invasor["pontos"]}


def test_remover_invasores_na_zona_critica():
    """Invasor que alcanca a zona critica deve ser removido e devolvido."""
    invasor = criar_invasor("data_drift", 100)
    invasor["y"] = 590
    invasores = [invasor]

    escapados = remover_invasores_na_zona_critica(invasores, 586)

    assert escapados == [invasor]
    assert invasores == []


def test_invasor_longe_da_zona_critica_permanece():
    """Invasor acima da zona critica deve continuar na lista."""
    invasor = criar_invasor("data_drift", 100)
    invasor["y"] = 100
    invasores = [invasor]

    escapados = remover_invasores_na_zona_critica(invasores, 586)

    assert escapados == []
    assert len(invasores) == 1


def test_colisoes_com_jogador():
    """Invasor sobre o jogador deve ser removido e devolvido como impacto."""
    jogador = criar_jogador()
    invasor = criar_invasor("data_drift", jogador["x"])
    invasor["y"] = jogador["y"]
    invasores = [invasor]

    impactos = colisoes_com_jogador(jogador, invasores)

    assert impactos == [invasor]
    assert invasores == []


# ---------------------------------------------------------------------------
# Progresso de ondas
# ---------------------------------------------------------------------------


def test_onda_finalizada_sem_spawn_e_sem_invasores():
    """Onda termina quando nao ha mais surgimentos nem invasores na tela."""
    assert onda_finalizada(0, []) is True


def test_onda_nao_finalizada_com_invasores_na_tela():
    """Onda continua enquanto houver invasores ativos."""
    assert onda_finalizada(0, [{"x": 0}]) is False


def test_onda_nao_finalizada_com_spawn_pendente():
    """Onda continua enquanto houver invasores para surgir."""
    assert onda_finalizada(3, []) is False


def test_eh_ultima_onda():
    """Deve reconhecer a ultima onda configurada da partida."""
    assert eh_ultima_onda(5, 5) is True
    assert eh_ultima_onda(2, 5) is False


def test_chefe_move_e_recebe_dano_dos_tiros():
    """Model Decay deve usar apenas movimento horizontal e contador de vida."""
    chefe = criar_chefe()
    x_inicial = chefe["x"]
    mover_chefe(chefe)
    assert chefe["x"] != x_inicial

    chefe["vida"] = 1
    tiros = [
        {
            "x": chefe["x"] + 10,
            "y": chefe["y"] + 10,
            "largura": 8,
            "altura": 14,
        }
    ]
    acertos, derrotado = processar_tiros_no_chefe(tiros, chefe)

    assert acertos == 1
    assert derrotado is True
    assert tiros == []


# ---------------------------------------------------------------------------
# Recorde e ranking (lógica)
# ---------------------------------------------------------------------------


def test_atualizar_recorde_quando_pontuacao_maior():
    """Pontuacao maior que o recorde deve gerar novo recorde a salvar."""
    assert atualizar_recorde(100, 50) == (100, True)


def test_atualizar_recorde_quando_pontuacao_menor():
    """Pontuacao menor nao deve alterar o recorde nem pedir gravacao."""
    assert atualizar_recorde(30, 50) == (50, False)


def test_atualizar_ranking_ordena_decrescente():
    """O ranking deve ficar ordenado da maior para a menor pontuacao."""
    assert atualizar_ranking([100, 50], 75) == [100, 75, 50]


def test_atualizar_ranking_limita_tamanho():
    """O ranking deve manter apenas as maiores pontuacoes."""
    ranking = atualizar_ranking([90, 80, 70, 60, 50], 85)

    assert len(ranking) == 5
    assert ranking == [90, 85, 80, 70, 60]


def test_ranking_detalhado_filtra_dificuldade_e_modo():
    """Pontuações do Fácil não devem competir com o Difícil."""
    ranking = []
    for nome, pontos, dificuldade, modo in (
        ("ANA", 100, "facil", "solo"),
        ("BOB", 80, "dificil", "solo"),
        ("CAR", 120, "dificil", "solo"),
        ("DUP", 200, "dificil", "coop"),
    ):
        ranking = atualizar_ranking_detalhado(
            ranking,
            {
                "nome": nome,
                "pontos": pontos,
                "dificuldade": dificuldade,
                "modo": modo,
                "cenario": "operacao_completa",
                "assistencia": False,
            },
        )

    filtrado = filtrar_ranking_detalhado(ranking, "dificil", "solo")
    assert [entrada["nome"] for entrada in filtrado] == ["CAR", "BOB"]


# ---------------------------------------------------------------------------
# Efeitos visuais (partículas e anéis de explosão)
# ---------------------------------------------------------------------------


def test_criar_efeito_explosao_gera_anel_e_particulas():
    """A explosao deve conter um anel e a quantidade pedida de particulas."""
    efeitos = criar_efeito_explosao(100, 100, (255, 0, 0), quantidade=8)

    aneis = [efeito for efeito in efeitos if efeito["tipo"] == "anel"]
    particulas = [efeito for efeito in efeitos if efeito["tipo"] == "particula"]

    assert len(aneis) == 1
    assert len(particulas) == 8


def test_criar_efeito_explosao_sem_anel():
    """Com com_anel=False, apenas particulas devem ser criadas."""
    efeitos = criar_efeito_explosao(0, 0, (255, 0, 0), quantidade=4, com_anel=False)

    assert all(efeito["tipo"] == "particula" for efeito in efeitos)
    assert len(efeitos) == 4


def test_atualizar_efeitos_move_particula():
    """A particula deve se deslocar conforme sua velocidade."""
    particula = {
        "tipo": "particula", "x": 0, "y": 0, "vx": 2.0, "vy": 0.0,
        "raio": 3, "cor": (255, 0, 0), "vida": 5, "vida_max": 5,
    }

    efeitos = atualizar_efeitos([particula])

    assert efeitos[0]["x"] == 2.0
    assert efeitos[0]["vida"] == 4


def test_atualizar_efeitos_remove_esgotados():
    """Efeitos com vida zerada devem ser descartados."""
    particula = {
        "tipo": "particula", "x": 0, "y": 0, "vx": 0.0, "vy": 0.0,
        "raio": 3, "cor": (255, 0, 0), "vida": 1, "vida_max": 1,
    }

    assert atualizar_efeitos([particula]) == []


def test_atualizar_efeitos_expande_anel():
    """O raio do anel de choque deve crescer a cada atualizacao."""
    anel = {
        "tipo": "anel", "x": 0, "y": 0, "cor": (255, 0, 0),
        "raio": 3, "velocidade_raio": 2.0, "vida": 10, "vida_max": 10,
    }

    efeitos = atualizar_efeitos([anel])

    assert efeitos[0]["raio"] == 5.0


# ---------------------------------------------------------------------------
# Persistência em arquivo (usa diretório temporário do pytest)
# ---------------------------------------------------------------------------


def test_carregar_recorde_arquivo_existente(tmp_path):
    """Deve ler o valor inteiro salvo no arquivo de recorde."""
    caminho = tmp_path / "recorde.txt"
    caminho.write_text("120", encoding="utf-8")

    assert carregar_recorde(str(caminho)) == 120


def test_carregar_recorde_arquivo_inexistente(tmp_path):
    """Sem arquivo de recorde, o valor inicial deve ser 0."""
    caminho = tmp_path / "nao_existe.txt"

    assert carregar_recorde(str(caminho)) == 0


def test_carregar_recorde_arquivo_vazio(tmp_path):
    """Arquivo vazio deve resultar em recorde 0."""
    caminho = tmp_path / "recorde.txt"
    caminho.write_text("", encoding="utf-8")

    assert carregar_recorde(str(caminho)) == 0


def test_salvar_recorde_grava_valor(tmp_path):
    """O recorde salvo deve poder ser lido de volta."""
    caminho = tmp_path / "recorde.txt"

    salvar_recorde(str(caminho), 250)

    assert carregar_recorde(str(caminho)) == 250


def test_salvar_e_carregar_ranking(tmp_path):
    """O ranking salvo deve ser recuperado na mesma ordem."""
    caminho = tmp_path / "ranking.txt"

    salvar_ranking(str(caminho), [300, 200, 100])

    assert carregar_ranking(str(caminho)) == [300, 200, 100]


def test_carregar_ranking_arquivo_inexistente(tmp_path):
    """Sem arquivo de ranking, a lista deve comecar vazia."""
    caminho = tmp_path / "nao_existe.txt"

    assert carregar_ranking(str(caminho)) == []


def test_carregar_ranking_ignora_linhas_invalidas(tmp_path):
    """Linhas que nao sao numeros devem ser ignoradas na leitura."""
    caminho = tmp_path / "ranking.txt"
    caminho.write_text("100\nabc\n\n50\n", encoding="utf-8")

    assert carregar_ranking(str(caminho)) == [100, 50]


def test_salvar_e_carregar_configuracoes(tmp_path):
    """Preferências de acessibilidade devem persistir entre execuções."""
    caminho = tmp_path / "configuracoes.txt"
    configuracoes = {
        "nivel_volume": 2,
        "efeitos_reduzidos": True,
        "derrotas_consecutivas": 2,
        "assistencia": True,
        "dificuldade": "facil",
    }

    salvar_configuracoes(str(caminho), configuracoes)

    assert carregar_configuracoes(str(caminho)) == configuracoes


def test_salvar_e_carregar_ranking_detalhado(tmp_path):
    """Contexto da pontuação deve sobreviver à escrita em arquivo."""
    caminho = tmp_path / "ranking_detalhado.txt"
    ranking = [
        {
            "nome": "MAR",
            "pontos": 450,
            "dificuldade": "normal",
            "modo": "coop",
            "cenario": "black_friday",
            "assistencia": True,
        }
    ]
    salvar_ranking_detalhado(str(caminho), ranking)
    assert carregar_ranking_detalhado(str(caminho)) == ranking


def test_relatorio_calcula_percentuais_e_recomendacao():
    """O debriefing deve transformar contadores em linguagem útil."""
    metricas = relatorios.criar_metricas()
    metricas["tiros_disparados"] = 20
    metricas["acertos"] = 10
    metricas["destruidos_por_tipo"] = {"data_drift": 8}
    metricas["escaparam"] = 2
    metricas["combo_maximo"] = 4

    resumo = relatorios.criar_resumo(
        metricas, 60, "normal", 1, "operacao_completa"
    )

    assert resumo["precisao"] == 50
    assert resumo["contencao"] == 80
    assert relatorios.recomendacao_mlops(resumo)




def test_carregar_configuracoes_ignora_linhas_invalidas(tmp_path):
    """Arquivo parcialmente inválido não deve impedir a inicialização."""
    caminho = tmp_path / "configuracoes.txt"
    caminho.write_text(
        "nivel_volume=abc\nlinha_sem_igual\nefeitos_reduzidos=True\n",
        encoding="utf-8",
    )

    assert carregar_configuracoes(str(caminho)) == {"efeitos_reduzidos": True}
