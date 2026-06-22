# Roteiro da apresentação final

Sugestão de duração: 5 a 7 minutos.

## 1. Abertura — 30 segundos

“Drift Invaders é um jogo arcade de defesa feito em Python e Pygame. A proposta
é proteger um pipeline de Machine Learning contra anomalias representadas por
invasores. É possível jogar sozinho ou em cooperação local.”

## 2. Demonstração — 2 minutos

1. Mostrar a introdução e explicar a analogia com um pipeline de MLOps.
2. Mostrar as três dificuldades e escolher `2 JOGADORES` no Normal.
3. Demonstrar os controles independentes de P1 e P2.
4. Destruir invasores e apontar os placares separados no HUD.
5. Apontar o aviso de spawn, os guias de mira e a contagem segura da onda.
6. Mostrar que impactos simultâneos retiram uma vida e ativam o escudo.
7. Coletar o chip dourado e mostrar o tiro triplo.
8. Mostrar o chefe Model Decay e um dos novos bônus.
9. Abrir o relatório final com `T` e explicar contenção e precisão.
10. Se o tempo permitir, demonstrar cenários, contraste e ranking por categoria.

## 3. Regras — 40 segundos

- Cinco ondas progressivas e cinco tipos de anomalias.
- Vidas compartilhadas: 5 no Fácil, 4 no Normal e 3 no Difícil.
- Cada acerto pontua para o autor do tiro e para a equipe.
- Vitória ao concluir a quinta onda; derrota ao perder todas as vidas.
- O ranking guarda as cinco melhores pontuações totais.
- A campanha termina com o chefe Model Decay.

## 4. Conceitos da disciplina — 1 minuto

- listas para tiros, invasores, jogadores, bônus e ranking;
- dicionários para representar entidades e configurações;
- condicionais e laços no loop e nas regras;
- funções e módulos para separar responsabilidades;
- leitura e escrita de arquivos para recorde, ranking e preferências;
- testes automatizados das funções de lógica.

## 5. Organização do código — 50 segundos

- `main.py` inicia o jogo;
- `config.py` reúne constantes e ondas;
- `funcoes.py` contém regras testáveis sem abrir janela;
- `dados.py` lê e grava os arquivos;
- `audio.py` gera os efeitos sonoros sem assets externos;
- `conteudo_mlops.py` guarda glossário e cenários;
- `relatorios.py` calcula as métricas e gera o debriefing;
- `sprites.py` gera os gráficos por código;
- `jogo.py` coordena eventos, atualização e desenho;
- `tests/test_logica.py` verifica as regras.

## 6. Desafios — 40 segundos

Destacar a separação entre lógica e visual, o tratamento seguro das colisões, o
rebalanceamento das ondas, a acessibilidade e a adaptação do placar para dois
jogadores. Explicar que o multiplayer é local, sem rede, para manter a solução
dentro do escopo sugerido.

O arquivo `docs/guia_mlops.md` contém as explicações em linguagem simples caso
algum integrante queira revisar os conceitos antes da apresentação.

## 7. Template e encerramento — 30 segundos

O template oficial forneceu a estrutura de pastas, o ponto de entrada e uma
spritesheet de exemplo. A estrutura foi preservada e expandida. Os gráficos da
versão final, inclusive os sons, são gerados por código, e as referências estão documentadas no
README.

## Divisão sugerida entre integrantes

- Integrante 1: proposta e regras.
- Integrante 2: demonstração e multiplayer.
- Integrante 3: conceitos e organização do código.
- Integrante 4: testes, desafios e template.

Todos devem saber explicar o fluxo geral e executar o jogo.

## Checklist antes de apresentar

- instalar as dependências e testar `python main.py`;
- testar as teclas de ambos os jogadores;
- fechar aplicativos que possam capturar `F11`, setas ou `Enter`;
- deixar a pasta do projeto e o terminal prontos;
- ter uma cópia do ZIP e do repositório em local acessível;
- executar `python -m pytest -q` e guardar o resultado.
