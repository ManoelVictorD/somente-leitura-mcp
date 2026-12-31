# Instruções do controlador: Somente Leitura MCP

Registro de 31/12/2026, conforme o artigo 39 da LGPD. Quando a
consulta alcança banco com dado pessoal de cliente, o dono do
banco é o controlador e quem opera o servidor para ele é operador:
só lê segundo a instrução registrada, sem finalidade própria.

## Instrução registrada por operação

| Operação | Finalidade instruída | Dado | Prazo | Medida de segurança |
|---|---|---|---|---|
| Consulta de leitura | responder a pergunta do controlador | só as colunas da consulta aprovada | no ato, sem cópia guardada | gramática somente leitura, parâmetro ligado, teto de linhas |
| Listagem de esquema | conhecer a estrutura para consultar | nome de tabela e coluna | no ato | sem conteúdo de linha |
| Auditoria | provar o que foi lido e recusado | veredito, ferramenta, motivo, resumo | retenção definida pelo controlador | resumo sem consulta em claro, arquivo 0600 |

## Regras do operador

1. Sem finalidade própria: dado lido de um cliente nunca alimenta
   outro cliente, estudo ou produto.
2. Consulta fora da instrução é recusada antes de executar, e a
   recusa fica na auditoria.
3. Suboperador só com autorização escrita do controlador, com esta
   instrução repassada por escrito.
4. Instrução ilícita, como ler base sem base legal, é recusada e
   registrada.
5. O controlador verifica a observância lendo a auditoria e anota
   data, escopo e resultado.
