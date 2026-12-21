# Modelo de ameaças: somente-leitura-mcp

## Ativos

Integridade do banco operacional do dono, dado que só devia ser lido, disponibilidade do processo local e o registro de auditoria.

## Fronteiras

Quem chama a ferramenta é entrada não confiável: agente processando conteúdo de terceiro pode pedir qualquer consulta. O banco é decisão do dono na configuração, nunca do pedido. Transporte stdio local, sem rede.

| Ameaça | Controle | Teste |
|---|---|---|
| SELECT INTO gravando resultado em tabela nova | INTO negado em qualquer posição do parser | `test_escrita_recusada`, `test_escrita_pelas_ferramentas` |
| DML dentro de CTE com RETURNING | Palavra proibida varrida em toda a instrução, não só no início | `test_escrita_recusada` |
| DDL, PRAGMA, ATTACH, VACUUM | Conjunto fechado de palavras proibidas, authorizer nega a ação | `test_escrita_recusada` |
| Segunda instrução depois de ponto e vírgula | Instrução única, ponto e vírgula só como último token | `test_escrita_recusada` |
| Comentário executável do MySQL e dica de otimizador | Comentário `/*!` e `/*+` recusados na tokenização | `test_escrita_recusada` |
| Palavra proibida escondida em literal virando comando | Literal é token próprio: dentro dele é dado, fora é palavra | `test_palavra_proibida_em_literal_e_dado` |
| Literal com prefixo, citação por dólar, escape com barra | Fora da gramática, recusados na forma | `test_escrita_recusada` |
| Função que lê ou escreve arquivo, carrega extensão | Nome negado quando chamado como função | `test_escrita_recusada` |
| Trava de linha FOR UPDATE segurando escrita futura | FOR UPDATE e afins recusados | `test_escrita_recusada` |
| Consulta pesada travando o processo | Vigia de passos e tempo, teto de linhas e de célula | `test_executar_leitura_com_teto` |
| Parâmetro concatenado virando injeção | Marcador ligado, tipo e tamanho conferidos | `test_executar_com_parametro_ligado` |
| Auditoria vazar SQL ou resultado | Só veredito, motivo, resumo e linhas | `test_auditoria_sem_sql_nem_resultado` |
| Injeção de prompt pedindo escrita | Pedido é consulta, nunca instrução; parser decide | `test_fixtures_nao_escrevem` |
| Abuso por volume de chamadas | Limite por ferramenta por minuto | rate limit nas ferramentas |
| Escrita ou execução pelo agente | Superfície somente leitura, sem rede, sem comando | E2E lista as oito ferramentas |

## Cobertura da baseline

- **A57 a A64, servidor MCP:** transporte sem rede, ferramenta de conjunto fechado, argumento validado por modelo fechado, saída como dado, limite de chamadas, auditoria sem segredo, caso versionado com frescor, detecção e resposta exercitada em `INCIDENT-RESPONSE.md`.
- **Leitura por construção:** parser que aceita só SELECT, WITH e VALUES, palavra proibida em qualquer posição, banco mode=ro com query_only, authorizer que nega escrita, tetos declarados.
- **A49 detecção:** canário plantado em 21/12/2026 no README e aqui, com trava `canary-trava` conferindo presença por leitura de arquivo, nunca acessando a URL.

Canário de detecção plantado em 21/12/2026: https://np1bvzj86dvv89y0pfsz6wyff.canarytokens.com/ presente também no README, conferido por leitura de arquivo pela trava `canary-trava`. A URL nunca é acessada pela automação. Acesso indica leitura indevida fora do fluxo esperado e alerta o mantenedor.
