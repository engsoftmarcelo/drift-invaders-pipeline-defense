# Proposta do jogo

## Identificação

**Nome:** Drift Invaders: The Pipeline Defense  
**Tipo:** arcade de defesa e tiro 2D, com modo solo e cooperativo local  
**Tecnologias:** Python, Pygame Community Edition e pytest

### Integrantes

- Júlia Vitória Santiago Assunção
- Marcelo Gomes de Oliveira Junior
- Paulo Cirelli Fideles de Melo
- Victor Cândido Leite

## Descrição geral

O jogo representa um pipeline de Machine Learning em produção. O jogador
controla um Guardião na base da tela e dispara correções contra anomalias que
descem em direção à zona crítica. Na versão final, uma segunda pessoa pode
participar localmente no mesmo teclado, cooperando na defesa do pipeline.

O tema aproxima uma mecânica conhecida de conceitos de dados e MLOps sem exigir
conhecimento técnico para jogar. A proposta mantém um escopo simples: movimento
horizontal, disparos, colisões, ondas e pontuação. Explicações curtas e um
relatório final ajudam alunos iniciantes sem interromper o ritmo da partida.

## Objetivo do jogador

Eliminar as anomalias, conservar ao menos uma das vidas compartilhadas e
concluir cinco ondas progressivamente mais difíceis. O objetivo secundário é
obter uma pontuação total capaz de entrar no ranking top 5.

## Regras principais

1. A partida começa com 5 vidas no Fácil, 4 no Normal ou 3 no Difícil.
2. Os Guardiões movem-se apenas na horizontal e possuem recarga entre disparos.
3. Um tiro elimina o primeiro invasor com que colidir.
4. Cada tipo de invasor concede uma quantidade diferente de pontos.
5. Invasores que alcançam a zona crítica ou uma nave removem uma vida.
6. Chips dourados concedem tiro triplo temporário a quem os coleta.
7. Uma onda termina quando não restam invasores ativos ou pendentes.
8. No modo cooperativo, os placares são individuais e as vidas são da equipe.
9. Impactos simultâneos retiram no máximo uma vida e ativam proteção temporária.
10. Cada onda começa com uma contagem segura e avisos indicam o próximo spawn.
11. A campanha termina com o chefe simples Model Decay.

## Vitória, derrota e encerramento

- **Vitória:** terminar a quinta onda com pelo menos uma vida.
- **Derrota:** perder todas as vidas antes de concluir a campanha.
- **Encerramento voluntário:** pressionar `Esc` ou fechar a janela.
- Depois do resultado, `R` reinicia e `M` retorna ao menu.

## Elementos previstos e realizados

- um ou dois Guardiões controláveis;
- cinco tipos de invasores;
- cinco ondas configuradas por dicionários;
- tiros e colisões retangulares;
- chip de bônus de tiro triplo;
- pontuação total e individual;
- vidas, recorde e ranking;
- menu, pausa, banners e telas de vitória/derrota;
- introdução educativa relacionando cada mecânica aos conceitos de MLOps;
- tutoriais contextuais e relatório final;
- cenários temáticos configurados por dicionários;
- chefe Model Decay com movimento horizontal e barra de vida;
- ranking detalhado por dificuldade e modo;
- três dificuldades e assistência opcional;
- indicadores de perigo, guias de mira e escudo de invulnerabilidade;
- sons gerados por código, volume e efeitos visuais reduzidos;
- partículas, estrelas, tremor e indicadores visuais.

## Controles

- Solo: `A`/`D` ou setas; segurar `Espaço` para atirar.
- Cooperativo P1: `A`/`D`; segurar `Espaço`.
- Cooperativo P2: setas; segurar `Enter`, `Shift direito`, `Ctrl direito` ou `0`.
- Menu: `F`, `N` e `D` escolhem a dificuldade; `V` volume; `E` efeitos.
- Menu: `C` troca cenário, `Tab` altera iniciais e `H` muda contraste.
- Gerais: `I` revê a explicação, `T` relatório, `P` pausa e `Esc` sai.

## Estruturas de dados

- **Dicionários:** estado geral, jogadores, tiros, invasores, bônus, efeitos e
  catálogo de tipos.
- **Listas:** coleções de entidades, configurações das ondas e ranking.
- **Tuplas:** cores, posições e vetores usados no desenho.
- **Inteiros e booleanos:** pontos, vidas, temporizadores e flags de estado.

## Uso de arquivos

- `data/recorde.txt`: maior pontuação total.
- `data/ranking.txt`: cinco melhores pontuações em ordem decrescente.
- `data/configuracoes.txt`: dificuldade, volume, efeitos e assistência.
- `data/ranking_detalhado.txt`: nome, pontos, dificuldade, modo e cenário.
- `data/ultima_partida.txt`: métricas e recomendação da última operação.
- Leitura no início da partida e gravação única ao final.
- Valores ausentes ou inválidos são tratados sem impedir a execução.

## Testes planejados e implementados

- cálculo de pontos e dano;
- limites de movimento e colisões;
- criação e deslocamento de entidades;
- autoria do tiro e pontuação no multiplayer;
- disparo contínuo, dificuldades e configuração das ondas;
- limitação de dano, invulnerabilidade e faixas de spawn;
- coleta e duração lógica do bônus;
- conclusão de ondas, vitória e derrota;
- atualização de recorde e ranking;
- leitura e escrita dos arquivos de dados;
- criação e atualização dos efeitos visuais como dados.
- cenários, relatório, ranking detalhado e chefe final.

## Organização e modularização

- `config.py`: regras configuráveis e constantes;
- `funcoes.py`: lógica pura, sem dependência da janela;
- `dados.py`: persistência em texto;
- `audio.py`: efeitos sonoros matemáticos gerados em memória;
- `conteudo_mlops.py`: explicações e cenários;
- `relatorios.py`: métricas e relatório textual;
- `sprites.py`: construção dos elementos visuais;
- `jogo.py`: eventos, atualização de estado e renderização;
- `tests/`: testes das regras.

## Dificuldades esperadas e encontradas

- equilibrar velocidade, quantidade e intervalo dos invasores;
- separar a lógica da renderização para permitir testes;
- impedir que duas entidades fossem removidas incorretamente durante colisões;
- adaptar a pontuação para dois jogadores mantendo um ranking de equipe;
- acomodar informações no HUD sem perder legibilidade;
- manter o jogo fluido com efeitos e escala de janela.
- tornar a curva justa para iniciantes sem remover o desafio original;
- oferecer feedback acessível sem depender somente de cor ou som.

## Escopo mínimo e evolução final

O escopo mínimo previa uma nave, movimento, disparo, um tipo de inimigo,
pontuação, vidas e condição de encerramento. Depois dessa base funcional foram
adicionados ondas, novos inimigos, persistência, ranking, bônus, efeitos,
multiplayer local, dificuldades, assistência, áudio procedural, pausa e menu.
Não foi implementado multiplayer em rede,
inventário, física avançada ou inteligência artificial elaborada, respeitando a
recomendação do enunciado.

## Recursos externos

O projeto usa o template oficial da disciplina e as bibliotecas Pygame CE e
pytest. Não utiliza assets externos durante a execução: gráficos e sons são
gerados por código e as fontes vêm do sistema operacional. As referências e
links estão registrados no `README.md`.
