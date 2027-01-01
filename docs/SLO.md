# SLO

- Veredito do parser em tempo de conferência local, sem rede: alvo p95 abaixo de 300 ms.
- Leitura legítima dentro da raiz: alvo p95 abaixo de 300 ms para arquivo dentro do teto.
- Demonstração no Pages: disponibilidade do GitHub Pages, conferida pelo workflow de uptime.
- Base do caso dentro da validade: workflow de frescor falha quando vence, antes de virar dado velho silencioso.

## Alerta por taxa de queima

Objetivo de disponibilidade da demonstração: 99% das verificações
horárias no mês, orçamento de erro de 1%. Queima de 6 ou mais em
janela longa de 24 h com janela curta de 1 h é incidente; 3 ou mais
em 72 h com 6 h é correção priorizada; 1 ou mais em 30 dias com 72 h
revisa o orçamento. Cálculo executável em `scripts/taxa_de_queima.py` e regra completa
em `docs/RUNBOOK.md`.

## Caixa-preta combinada à caixa-branca: 31/12/2026 (ESP-10)

Inventário na leitura do capítulo Monitoring Distributed Systems do
Google SRE Book. Sintoma de fora: ferramenta MCP sem responder,
consulta de leitura recusada sem motivo ou resultado vazio
inesperado para o agente. Causa por dentro: auditoria com veredito,
ferramenta e motivo de cada aceitação e recusa, limite de chamadas
e estado do banco configurado pelo dono. Chamado imediato só para
sintoma ativo: servidor fora do ar para quem chama ou leitura
legítima recusada em série. Detalhe interno sem sintoma, como
recusa isolada de escrita, fica em auditoria, sem chamado. Prova
executável: `tests/test_esp_2026_12_31.py` liga veredito e
auditoria do mesmo fato.

## Quando chamar uma pessoa (ESP-20, 2027-01-01)

O chamado exige quebra da promessa central: escrita aceita onde devia recusar ou leitura legitima recusada em serie para o agente, acao possivel agora (fechar o servidor, trocar o banco configurado ou corrigir o parser) e impacto visivel em quem consulta. Recusa correta de escrita e consulta malformada isolada ficam na auditoria, sem acordar ninguem.
