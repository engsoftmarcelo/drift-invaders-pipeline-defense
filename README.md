# Drift Invaders: The Pipeline Defense

Projeto final da disciplina de Introdução a Algoritmos/Programação da PUC Minas,
desenvolvido em Python com Pygame a partir do template oficial da disciplina.

O jogo é um arcade 2D inspirado em jogos de defesa espacial. Um ou dois
**Guardiões do Pipeline** protegem um sistema de Machine Learning contra
anomalias como *Data Drift*, *Schema Break* e *Latency Spike*.

> **Status — Semana 4:** versão final completa, funcional e executável, com
> campanha solo, multiplayer cooperativo local, cinco ondas, bônus, pausa,
> três dificuldades, recursos de acessibilidade, ranking persistente, testes
> automatizados e documentação final.

## Integrantes

- Júlia Vitória Santiago Assunção
- Marcelo Gomes de Oliveira Junior
- Paulo Cirelli Fideles de Melo
- Victor Cândido Leite

## Recursos implementados

- Menu inicial com seleção de 1 ou 2 jogadores.
- Introdução explicando pipeline, monitoramento e cada anomalia de MLOps.
- Explicação contextual na primeira aparição de cada ameaça.
- Quatro cenários: operação completa, Black Friday, migração e novo mercado.
- Multiplayer cooperativo local no mesmo teclado, sem conexão de rede.
- Cinco ondas progressivas e cinco tipos de anomalias.
- Pontuação total e placar individual de P1/P2 no modo cooperativo.
- Dificuldades Fácil, Normal e Difícil; o nível Difícil preserva o ritmo original.
- Disparo contínuo ao segurar a tecla, aviso de surgimento e guias de mira.
- Vidas compartilhadas, escudo temporário após dano, vitória e derrota.
- Bônus **Retraining Boost**, que concede tiro triplo por 10 segundos ao
  jogador que coletá-lo.
- Recorde e ranking top 5 persistidos em arquivos de texto.
- Pausa, tela cheia, sons gerados por código, volume e efeitos reduzidos.
- Assistência opcional e transparente após derrotas consecutivas.
- Combos, resposta rápida e relatório de operação ao final.
- Chefe final **Model Decay** e três bônus temáticos.
- Ranking com iniciais separado por dificuldade e modo.
- Preferências persistidas em `data/configuracoes.txt`.
- Lógica separada da interface e coberta por testes automatizados.

O multiplayer é **local**, escolha compatível com a recomendação do enunciado
de evitar multiplayer em rede e outras soluções complexas para o nível da
disciplina.

## Como jogar

1. Execute `python main.py` e leia a explicação da missão de MLOps.
2. Pressione `Enter` ou `Espaço` para chegar ao menu.
3. No menu, pressione `1` para jogar sozinho ou `2` para iniciar o modo
   cooperativo local.
4. Elimine as anomalias antes que atinjam a faixa vermelha.
5. Conclua as cinco ondas sem perder todas as vidas do pipeline.

### Controles

| Ação | 1 jogador | Jogador 1 no cooperativo | Jogador 2 no cooperativo |
| --- | --- | --- | --- |
| Mover | `A`/`D` ou setas | `A`/`D` | setas esquerda/direita |
| Atirar continuamente | segurar `Espaço` | segurar `Espaço` | segurar `Enter`, `Shift direito`, `Ctrl direito` ou `0` numérico |

Controles gerais:

- `1` / `2`: escolher o modo no menu;
- `F` / `N` / `D`: escolher Fácil, Normal ou Difícil;
- `Enter`: iniciar rapidamente o modo solo;
- `P`: pausar ou continuar;
- `V`: alternar volume entre mudo, normal e alto;
- `E`: alternar efeitos completos ou reduzidos;
- `H`: alternar alto contraste;
- `I`: abrir novamente a explicação da temática de MLOps;
- `C`: trocar o cenário no menu;
- `Tab`: informar três letras para o ranking;
- `T`: abrir ou fechar o relatório depois da partida;
- `A`: ativar assistência quando ela for oferecida;
- `F11`: alternar tela cheia;
- `R`: reiniciar depois da vitória ou derrota;
- `M`: voltar ao menu depois da vitória ou derrota;
- `Esc`: sair.

## Regras

- O pipeline começa com 5 vidas no Fácil, 4 no Normal e 3 no Difícil. A
  assistência concede uma vida adicional.
- Cada invasor destruído concede os pontos do seu tipo ao autor do tiro e ao
  total da equipe.
- Um ou mais impactos simultâneos removem no máximo uma vida e ativam um escudo
  de 1,5 segundo.
- Antes de cada onda há 2 segundos seguros para posicionamento.
- Um marcador mostra a faixa e o tipo do próximo invasor antes de ele surgir.
- A primeira aparição de cada ameaça pausa e explica problema e resposta.
- A quinta onda termina com o chefe Model Decay.
- Sequências de acertos formam combos; escapes e colisões encerram a sequência.
- A onda termina quando todos os invasores previstos foram eliminados ou
  escaparam.
- **Vitória:** concluir as cinco ondas com ao menos uma vida.
- **Derrota:** deixar a integridade do pipeline chegar a zero.
- Ao final, o total da equipe entra no ranking e pode se tornar o novo recorde.

### Dificuldades e acessibilidade

| Nível | Vidas | Ritmo | Tiro | Indicado para |
| --- | ---: | --- | ---: | --- |
| Fácil | 5 | mais lento | 9 px | primeira experiência |
| Normal | 4 | progressivo | 8 px | campanha padrão |
| Difícil | 3 | ritmo original | 5 px | jogadores experientes |

Após duas derrotas consecutivas, o jogo oferece assistência opcional: uma vida
adicional e inimigos 15% mais lentos. A opção de efeitos reduzidos remove tremor
de tela e diminui movimentos não essenciais sem alterar as regras.

### Anomalias

| Sigla | Tipo | Pontos | Característica |
| --- | --- | ---: | --- |
| DD | Data Drift | 10 | invasor básico |
| OB | Outlier Batch | 15 | mais veloz |
| SB | Schema Break | 20 | mais largo |
| LS | Latency Spike | 25 | estreito e muito veloz |
| CF | Corrupted Feature | 30 | surge na onda final |
| MD | Model Decay | 500 | chefe final com barra de estabilidade |

### Bônus temáticos

| Sigla | Bônus | Efeito |
| --- | --- | --- |
| RT | Retraining Boost | tiro triplo temporário |
| DV | Data Validator | desacelera as ameaças para a equipe |
| AS | Auto-Scaling | reduz a recarga de tiro do jogador |

## Instalação e execução

Requisitos: Python 3.10 ou mais recente e `pip`.

```bash
pip install -r requirements.txt
python main.py
```

Em alguns sistemas Linux, pode ser necessário instalar previamente as
bibliotecas do SDL exigidas pelo Pygame.

## Testes

```bash
python -m pytest -q
```

Os testes não abrem janela. Eles validam pontuação, vidas, limites, colisões,
criação e movimento de entidades, ondas, bônus, efeitos, autoria dos tiros no
multiplayer, disparo contínuo, dificuldades, assistência, proteção de dano,
cenários, chefe, relatório, placar individual, ranking e arquivos.

## Organização do projeto

```text
.
├── main.py                 # ponto de entrada
├── requirements.txt        # dependências
├── src/
│   ├── config.py           # constantes, cores, ondas e caminhos
│   ├── audio.py            # efeitos sonoros gerados por código
│   ├── conteudo_mlops.py   # glossário e cenários didáticos
│   ├── dados.py            # leitura e escrita de recorde/ranking
│   ├── funcoes.py          # regras e funções puras testáveis
│   ├── jogo.py             # eventos, estados, loop e renderização
│   ├── relatorios.py       # métricas e debriefing da partida
│   └── sprites.py          # gráficos gerados com primitivas do Pygame
├── tests/test_logica.py    # testes automatizados
├── data/                   # recorde e ranking em texto
│   └── configuracoes.txt   # dificuldade e preferências acessíveis
├── docs/
│   ├── proposta.md         # proposta exigida pelo enunciado
│   ├── guia_mlops.md       # explicação para iniciantes
│   └── roteiro_apresentacao.md
└── assets/                 # estrutura de recursos do template
```

## Conceitos da disciplina aplicados

- **Variáveis, condicionais e laços:** controle do estado e do loop principal.
- **Listas:** jogadores, tiros, invasores, bônus, efeitos, ondas e ranking.
- **Dicionários:** entidades, configuração dos inimigos e estado da partida.
- **Funções e modularização:** regras, persistência, visual e execução separados.
- **Entrada de dados:** eventos e estado das teclas no Pygame.
- **Saída de dados:** HUD, animações, mensagens e arquivos de ranking.
- **Leitura e escrita de arquivos:** recorde, ranking e configurações.
- **Métricas:** precisão, contenção, respostas, combos e tempo médio.
- **Testes:** funções de lógica executadas independentemente da janela.

O projeto evita orientação a objetos e rede para manter o código coerente com
os conteúdos introdutórios trabalhados na disciplina.

## Decisões técnicas

- A resolução lógica é 1280 × 720 e pode ser escalada pelo Pygame.
- As colisões usam retângulos AABB implementados em função própria.
- Dificuldades são dicionários com vidas, intervalos, velocidades e assistência
  de acerto; não existe IA complexa.
- Spawns usam nove faixas previsíveis e um aviso visual de 0,6 segundo.
- Dano simultâneo é limitado a uma vida e seguido por invulnerabilidade.
- Cada tiro armazena o identificador do jogador que o disparou; assim o acerto
  atualiza o placar correto sem criar classes ou estruturas avançadas.
- No cooperativo, os jogadores têm cores e bônus individuais, mas defendem a
  mesma reserva de vidas e compartilham o objetivo da campanha.
- Recorde e ranking são gravados apenas uma vez no fim de cada partida.
- Todos os gráficos e sons são gerados por código; os sprites são
  pré-renderizados para manter boa fluidez.
- Conteúdo educativo, cenários e relatórios ficam em módulos separados, usando
  apenas funções e dicionários adequados ao primeiro período.

## Recursos externos e referências

- [Template oficial da disciplina](https://github.com/ICEI-PUC-Minas-PPL-CDIA/IntroAlgs_pygame_template): estrutura inicial de pastas e o arquivo
  `assets/imagens/spritesheet.bmp`. A spritesheet permanece no repositório por
  fazer parte do template, mas não é usada na versão final do jogo.
- [Pygame Community Edition](https://pyga.me/): biblioteca usada para janela,
  entrada, desenho e temporização.
- [Documentação do Python](https://docs.python.org/3/): referência da linguagem.
- [pytest](https://docs.pytest.org/): ferramenta usada nos testes automatizados.
- [Google Cloud — MLOps](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning): referência para automação, validação, monitoramento e retreinamento.
- [Vertex AI Model Monitoring](https://cloud.google.com/vertex-ai/docs/model-monitoring/overview): referência para skew, drift e alertas.

Não são usadas imagens, músicas, efeitos sonoros ou fontes baixadas de terceiros.
Os elementos visuais são criados em `src/sprites.py`, os efeitos sonoros em
`src/audio.py`, e as fontes são obtidas do sistema operacional por
`pygame.font.SysFont`, com substituição automática.

## Documentação da entrega

- [Proposta do projeto](docs/proposta.md)
- [Roteiro sugerido para a apresentação](docs/roteiro_apresentacao.md)
- [Guia de MLOps para iniciantes](docs/guia_mlops.md)
