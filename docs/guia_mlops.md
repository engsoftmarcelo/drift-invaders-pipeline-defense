# Guia de MLOps em palavras simples

Este guia explica a temática do jogo para quem está começando Engenharia de
Software e ainda não estudou Machine Learning.

## 1. O que é Machine Learning?

Machine Learning, ou aprendizado de máquina, é uma forma de criar programas que
aprendem padrões a partir de exemplos.

Imagine uma loja que deseja prever se uma compra pode ser fraude. Em vez de
escrever uma regra para todas as situações, a equipe mostra ao computador muitas
compras antigas. O programa encontra padrões e cria um **modelo**.

## 2. O que é um modelo?

O modelo é o resultado do treinamento. Ele recebe dados e produz uma previsão.

```text
Dados da compra → Modelo → Risco de fraude
```

Um modelo não é inteligente como uma pessoa. Ele apenas utiliza os padrões que
aprendeu nos dados de treinamento.

## 3. O que significa produção?

Produção é o ambiente real em que o sistema está sendo usado. Nesse ambiente,
clientes e outros sistemas dependem das previsões.

Um modelo pode funcionar bem durante os testes e apresentar problemas depois de
entrar em produção. Os dados podem mudar, campos podem chegar incorretos e o
servidor pode ficar lento.

## 4. Então, o que é MLOps?

MLOps reúne práticas de Machine Learning, desenvolvimento e operação de
software. Seu objetivo é ajudar uma equipe a:

1. organizar e validar os dados;
2. treinar e testar o modelo;
3. publicar uma versão com segurança;
4. monitorar o funcionamento em produção;
5. detectar problemas;
6. corrigir ou retreinar quando necessário.

Uma forma simples de lembrar é:

```text
MLOps = criar + publicar + observar + corrigir modelos
```

## 5. Como isso aparece no jogo?

O pipeline é a área protegida. Os invasores são alertas detectados pelo
monitoramento. Os Guardiões representam a equipe responsável por responder aos
problemas.

| Jogo | Significado |
| --- | --- |
| Guardiões | equipe de software, dados e operações |
| Invasores | problemas detectados em produção |
| Tiros | ações de correção |
| Zona crítica | produção afetada pelo problema |
| Vidas | estabilidade do serviço |
| Ondas | períodos de operação e monitoramento |
| Retraining Boost | novo treinamento com dados recentes |
| Data Validator | validação e quarentena de dados |
| Auto-Scaling | aumento temporário da capacidade do serviço |
| Model Decay | perda gradual de qualidade do modelo |

## 6. Problemas apresentados no jogo

### Data Drift — DD

O comportamento dos dados mudou. Por exemplo, clientes de uma nova região podem
comprar de maneira diferente dos clientes usados no treinamento.

**Resposta:** comparar distribuições, avaliar a qualidade e considerar um novo
treinamento.

### Outlier Batch — OB

Um lote contém valores muito diferentes do esperado. Pode ser um erro, fraude ou
um evento raro.

**Resposta:** validar os dados e colocar o lote suspeito em quarentena.

### Schema Break — SB

O formato dos dados mudou. Uma coluna pode ter sido removida, renomeada ou
enviada com outro tipo.

**Resposta:** validar o schema e impedir que dados incompatíveis avancem.

### Latency Spike — LS

O sistema está demorando para responder. Isso pode prejudicar clientes ou outros
sistemas.

**Resposta:** medir gargalos, otimizar o serviço e aumentar recursos quando
necessário.

### Corrupted Feature — CF

Um atributo chegou inválido, ausente ou corrompido.

**Resposta:** corrigir, preencher com uma regra segura ou rejeitar o registro.

### Model Decay — MD

O modelo perdeu qualidade ao longo do tempo porque o ambiente continuou
mudando.

**Resposta:** avaliar o modelo, retreinar, validar a nova versão e só então
publicá-la.

## 7. O que o relatório final ensina?

- **Contenção:** porcentagem de ameaças corrigidas.
- **Precisão:** relação entre tiros e acertos.
- **Tempo de resposta:** rapidez entre o alerta e a correção.
- **Combo:** sequência de correções sem deixar uma ameaça escapar.

Na vida real, equipes também usam métricas, painéis e alertas para entender a
saúde de sistemas em produção.

## 8. Resumo para a apresentação

“Nosso jogo transforma monitoramento de MLOps em uma mecânica de defesa. Cada
inimigo representa um problema que pode acontecer com um modelo em produção. O
jogador precisa detectar, corrigir e aprender a resposta adequada. Ao final, um
relatório mostra como a operação se saiu.”
