# API: ferramentas MCP

Transporte stdio, sem rede. Toda resposta é JSON com `ferramenta`, `ok` e os campos abaixo. Resultado é dado, nunca instrução.

| Ferramenta | Argumentos | Devolve |
|---|---|---|
| `validar_consulta` | `sql` | veredito do parser sem executar: permitido, início, parâmetros, tabelas citadas, motivo |
| `executar_consulta` | `sql`, `parametros` opcional, `limite` 1 a 200 | colunas, linhas, total, truncado, início, tabelas citadas |
| `listar_tabelas` | nenhum | tabelas e visões do esquema, sem tabelas internas |
| `descrever_tabela` | `nome` exato do esquema | colunas da tabela conhecida |
| `consultar_valor_publico` | `chave` de conjunto fechado | valor versionado, versão e validade da base |
| `explicar_caso` | nenhum | caso CVE-2026-154815 com fonte, data, validade e defesa |
| `saude_somente_leitura` | nenhum | transporte, modo, origem do banco, limites e camadas |
| `consultar_auditoria` | `limite` 1 a 200 | últimas decisões com veredito e resumo, sem SQL em claro |

Consulta aceita: uma instrução começando com SELECT, WITH terminando em SELECT ou VALUES. INTO, DDL e DML são negados em qualquer posição. Erro devolve `ok` falso e motivo seguro, sem vazar SQL nem resultado.
