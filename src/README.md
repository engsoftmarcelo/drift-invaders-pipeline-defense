# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: menu, dificuldades, multiplayer, acessibilidade e renderização.
- `config.py`: constantes, dificuldades, ondas, cores, caminhos e FPS.
- `funcoes.py`: funções auxiliares de regra e lógica.
- `sprites.py`: geração por código dos sprites, fundo e efeitos visuais.
- `audio.py`: sons curtos gerados matematicamente em memória.
- `dados.py`: leitura e gravação de recorde, ranking e preferências.
- `conteudo_mlops.py`: glossário e cenários em dicionários.
- `relatorios.py`: métricas e relatório da última operação.

As regras que não dependem da janela permanecem em `funcoes.py`, o que permite
testá-las diretamente com `pytest`.
