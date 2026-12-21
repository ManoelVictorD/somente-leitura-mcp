# Arquitetura: somente-leitura-mcp

```text
cliente MCP (agente)
  | stdio, sem rede
server.py: oito ferramentas, instruções de leitura
tools.py: validação fechada, rate limit, auditoria, resposta JSON
parser.py: tokenização e gramática de leitura, palavra proibida em qualquer posição
banco.py: SQLite mode=ro, query_only, authorizer, vigia de tempo, tetos
auditoria.py: veredito e resumo SHA-256, arquivo opcional 0600
caso.py: base versionada do caso e valores públicos
```

Decisões: o banco nunca vem do pedido, só da configuração do dono; sem banco, demonstração em memória travada nas mesmas camadas; palavra proibida dentro de literal é dado e passa, fora dele recusa em qualquer posição; gramática estreita de propósito, literal com prefixo e citação por dólar ficam fora. Base do caso versionada em `data/caso.json`, sincronizada para pacote e demonstração por script conferido no CI.
