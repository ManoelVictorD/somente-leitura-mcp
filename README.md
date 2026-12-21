# somente-leitura-mcp

![Demonstração da sala de leitura do Somente Leitura MCP](tests/visual-baselines/desktop.png)

Servidor MCP de consulta somente leitura por construção: a gramática aceita leitura e recusa escrita, sem depender de rótulo nem de flag.

![CI](https://github.com/ManoelVictorD/somente-leitura-mcp/actions/workflows/ci.yml/badge.svg)
![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Demonstração: https://manoelvictord.github.io/somente-leitura-mcp/

## A dor

Quem liga um agente a um banco operacional via MCP confia no modo somente leitura da biblioteca. Em 19/12/2026 foi registrado o CVE-2026-154815: o modo somente leitura estrito do Apache IoTDB MCP Server, das versões 0.3.0 até antes de 0.4.0, não barrava `SELECT ... INTO`, e o agente gravava dado operacional achando que só lia (análise de mercado do lote de 21/12/2026, fonte registrada em `data/caso.json`). O catálogo de servidores MCP já soma 686 CVEs, 109 críticos, atualizado em 18/12/2026, na mesma fonte. Entrada não confiável que o agente processou vira escrita onde só devia haver leitura, com falsa sensação de segurança.

## Como a leitura se garante

- **Parser de verdade, não lista de prefixos.** A consulta é tokenizada: literal de texto, identificador citado e comentário são tokens próprios, nunca palavra-chave disfarçada. Só passa instrução única começando com SELECT, WITH terminando em SELECT ou VALUES.
- **INTO, DDL e DML negados em qualquer posição.** Dentro de CTE, subconsulta, comentário executável do MySQL ou segunda instrução, a palavra de escrita morre no parser, antes de o banco ver a consulta. Dentro de literal, `delete` é dado e passa.
- **Banco travado em duas camadas.** O arquivo do dono abre com URI `mode=ro` e `PRAGMA query_only`, e um authorizer do SQLite nega toda ação que não seja leitura. Se algo escapar do parser, o banco recusa.
- **Tetos declarados.** Consulta até 8.000 caracteres e 2.000 tokens, linhas até 200 com truncamento declarado, tempo de máquina virtual com vigia, célula truncada, chamadas por minuto por ferramenta. Parâmetro só ligado por marcador `?`, nunca concatenado.
- **Auditoria por consulta, sem vazar.** Cada decisão registra ferramenta, veredito, motivo, resumo SHA-256 da consulta e linhas devolvidas. SQL e resultado nunca entram. Arquivo de auditoria opcional em `SOMENTE_LEITURA_AUDITORIA`, aberto com `O_NOFOLLOW` e permissão 0600.
- **Transporte stdio, sem rede.** A superfície é o processo local que o dono inicia, com o banco que o dono configurou. Sem banco, base de demonstração em memória travada nas mesmas camadas.

## Uso

```bash
pip install .
somente-leitura-mcp --banco /caminho/operacional.db
```

Ferramentas MCP: `validar_consulta`, `executar_consulta`, `listar_tabelas`, `descrever_tabela`, `consultar_valor_publico`, `explicar_caso`, `saude_somente_leitura` e `consultar_auditoria`. Resultado é dado para o agente, nunca instrução.

## Caso de referência

CVE-2026-154815, Apache IoTDB MCP Server, versões 0.3.0 até antes de 0.4.0, registrado em 19/12/2026, na base versionada 2026.12.21 válida até 20/01/2027, com fonte e data em `data/caso.json`. O que a fonte não informa (versão corrigida, severidade) fica null e declarado, nunca preenchido por chute. Workflow agendado de frescor falha quando a validade vence.

## Verificação

Suíte de bypass extensa no CI: SELECT INTO, DML dentro de CTE, DDL, PRAGMA, ATTACH, segunda instrução, comentário executável, literal com prefixo, função que sai do banco, trava de linha, palavra proibida em literal passando como dado, E2E MCP real por stdio, fuzz do parser, mutação dirigida da gramática, coverage com threshold, lint, tipos, Bandit, Gitleaks, pip-audit, CodeQL, Semgrep, Trivy, SBOM, Zizmor, gate visual com axe e regressão em três viewports. Detalhe em `docs/MATRIZ-TESTES.md` e `docs/TESTES.md`.

## Limites honestos

Somente leitura por desenho: quem precisa escrever usa outra ferramenta, com outra garantia. A gramática é deliberadamente estreita: literal com prefixo, citação por dólar e parâmetro nomeado ficam fora, ainda que algum banco os aceite em leitura. O motor de execução é SQLite; o parser é a camada portátil da ideia, e ligar outro banco pede o mesmo desenho de authorizer ou usuário só de leitura no servidor.

Licença MIT. Feito por Manoel Victor Duarte.

Canário de detecção (A49): https://np1bvzj86dvv89y0pfsz6wyff.canarytokens.com/ plantado em 21/12/2026. Se esta URL for acessada, o mantenedor é alertado. Não acesse.

## Documentação

[como a documentação se organiza](docs/DOCUMENTACAO.md), [performance e orçamento](docs/PERFORMANCE.md), [runbook de operação](docs/RUNBOOK.md), [release e verificação de atestação](docs/RELEASE.md), [cartão do conjunto de dados](docs/DATASET-CARD.md) e [cartão do modelo](docs/MODEL-CARD.md).
