"""Leitura e escrita dos arquivos persistentes do jogo (recorde e ranking)."""


def salvar_recorde(caminho_arquivo, pontuacao):
    """Salva a pontuação recorde em arquivo texto."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(str(pontuacao))


def carregar_recorde(caminho_arquivo):
    """Carrega o recorde salvo; retorna 0 se não existir valor válido."""
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read().strip()

            if conteudo == "":
                return 0

            return int(conteudo)

    except (FileNotFoundError, ValueError):
        return 0


def salvar_ranking(caminho_arquivo, ranking):
    """Salva o ranking em arquivo texto, uma pontuação por linha."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        for pontuacao in ranking:
            arquivo.write(f"{pontuacao}\n")


def carregar_ranking(caminho_arquivo):
    """Carrega o ranking do arquivo; linhas inválidas são ignoradas."""
    ranking = []

    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                linha = linha.strip()

                if linha.isdigit():
                    ranking.append(int(linha))

    except FileNotFoundError:
        return []

    return ranking


def salvar_configuracoes(caminho_arquivo, configuracoes):
    """Salva preferências simples no formato chave=valor."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        for chave, valor in configuracoes.items():
            arquivo.write(f"{chave}={valor}\n")


def carregar_configuracoes(caminho_arquivo):
    """Carrega preferências conhecidas e ignora linhas inválidas."""
    configuracoes = {}
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                if "=" not in linha:
                    continue
                chave, valor = linha.strip().split("=", 1)
                configuracoes[chave] = valor
    except FileNotFoundError:
        return {}

    for chave in ("nivel_volume", "derrotas_consecutivas"):
        if chave in configuracoes:
            try:
                configuracoes[chave] = int(configuracoes[chave])
            except ValueError:
                configuracoes.pop(chave)

    for chave in ("efeitos_reduzidos", "assistencia", "alto_contraste"):
        if chave in configuracoes:
            configuracoes[chave] = configuracoes[chave].lower() == "true"

    return configuracoes


def salvar_ranking_detalhado(caminho_arquivo, ranking):
    """Salva nome, pontos, dificuldade, modo, cenário e assistência."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        for entrada in ranking:
            campos = [
                entrada["nome"],
                str(entrada["pontos"]),
                entrada["dificuldade"],
                entrada["modo"],
                entrada["cenario"],
                "sim" if entrada.get("assistencia", False) else "nao",
            ]
            arquivo.write(";".join(campos) + "\n")


def carregar_ranking_detalhado(caminho_arquivo):
    """Lê o ranking detalhado e ignora registros incompletos."""
    ranking = []
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                campos = linha.strip().split(";")
                if len(campos) != 6 or not campos[1].isdigit():
                    continue
                ranking.append(
                    {
                        "nome": campos[0][:3].upper() or "JOG",
                        "pontos": int(campos[1]),
                        "dificuldade": campos[2],
                        "modo": campos[3],
                        "cenario": campos[4],
                        "assistencia": campos[5] == "sim",
                    }
                )
    except FileNotFoundError:
        return []
    return ranking
