# Produto: somente-leitura-mcp

Para quem liga o agente a um banco operacional ou de séries temporais via MCP e quer leitura garantida pela gramática, sem confiar no rótulo somente leitura da biblioteca. Dor real: o modo somente leitura estrito do Apache IoTDB MCP Server não barrava SELECT INTO e o agente gravava onde só devia ler, como no CVE-2026-154815 registrado em 19/12/2026, versões 0.3.0 até antes de 0.4.0. Diferente de servidor de arquivos e de consulta em linguagem de busca: este garante a leitura no banco.

## Jobs e métricas

Jobs-to-be-done (JTBD): Quando o agente consulta o banco pela ferramenta, quero escrita impossível por construção, para nenhum pedido virar gravação disfarçada de leitura.

Métrica North Star: Consulta de leitura legítima responde com tetos declarados e veredito auditável, sem nenhum pedido de escrita passar disfarçado de leitura.

Métrica de guarda: INTO, DDL e DML são sempre recusados em qualquer posição, sem escrita nem rede.
