# Padrão de codificação segura: Somente Leitura MCP

Versão 1, 31/12/2026. Referência: NIST SP 800-218 (SSDF 1.1),
prática PW.5.1, padrão de codificação segura por linguagem.

## Python do servidor MCP (src/somente_leitura_mcp/, tests/)

1. Consulta só passa pela gramática de `parser.py`: uma instrução,
   começo de leitura, palavra de escrita recusada em qualquer
   posição e função que sai do banco recusada.
2. Valor de parâmetro vai ligado ao banco, nunca concatenado no
   texto da consulta; limite de linhas e de tempo sempre declarado.
3. Resultado é dado para o agente, nunca instrução; célula com
   texto de comando sai marcada como dado.
4. Auditoria guarda veredito, ferramenta, motivo e resumo do
   caminho, nunca a consulta em claro nem o conteúdo lido.
5. Erro devolve motivo curto da recusa, sem pilha, sem caminho do
   banco e sem trecho de dado de cliente.

## Ferramenta que cobra o padrão

Ruff com família S no `pyproject.toml`, `ruff check` e
`ruff format --check` no CI. O teste `tests/test_esp_2026_12_31.py`
confere a presença do padrão e da família S.
