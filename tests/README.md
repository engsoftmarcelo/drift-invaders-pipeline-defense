# Testes

Esta pasta contem testes automatizados do projeto.

## Arquivos

- `test_logica.py`: valida lógica, cenários, chefe, relatórios,
  acessibilidade, multiplayer e persistência.

## Como executar

```bash
python -m pytest
```

Os testes não abrem janela e usam diretórios temporários para não alterar o
recorde ou o ranking reais.

## Boas práticas

- Crie testes para toda regra de pontuacao, vidas e condicoes de fim de jogo.
- Prefira funcoes pequenas e testaveis no modulo `src/funcoes.py`.
