# Runbook de operacao: somente-leitura-mcp

O que se opera aqui: servidor MCP de consulta por stdio local, entrada
python -m somente_leitura_mcp ou comando somente-leitura-mcp, e
demonstracao estatica no GitHub Pages
(https://manoelvictord.github.io/somente-leitura-mcp/). Consulta
somente leitura por construcao: o parser em
src/somente_leitura_mcp/parser.py aceita so SELECT, WITH e VALUES e
nega INTO, DDL e DML em qualquer posicao, e o banco em
src/somente_leitura_mcp/banco.py abre em mode=ro com authorizer.
Ferramentas: validar, executar, listar_tabelas, descrever_tabela,
consultar_valor_publico, explicar_caso, saude, consultar_auditoria.
A auditoria registra sem SQL em claro, com caminho opcional na
variavel SOMENTE_LEITURA_AUDITORIA. O caso de referencia e o
CVE-2026-154815, em src/somente_leitura_mcp/data/caso.json.

## Sintomas

- Consulta de escrita aceita, ou SELECT com INTO gravando tabela.
  E critico: desligue o servidor no cliente MCP imediatamente.
- SELECT legitimo recusado, por exemplo WITH de leitura ou VALUES
  simples barrados como se fossem escrita.
- Auditoria contendo SQL em claro ou valor de linha consultada.
  Auditoria e sem SQL por desenho, entao isso e vazamento.
- Ferramenta saude acusando banco nao configurado ou base do caso
  vencida, com o workflow de frescor reprovando.
- Demonstracao fora do ar, ou explicando caso diferente do pacote.

## Diagnostico com comandos do repo

```bash
python3 -m pip install -e ".[dev]"
python -c "import somente_leitura_mcp"
python scripts/check_frescor.py
python scripts/check_data.py
python scripts/taxa_de_queima.py --help
python -m pytest -q
curl -I https://manoelvictord.github.io/somente-leitura-mcp/
```

- Escrita suspeita: reproduza somente contra banco de teste
  descartavel, usando a ferramenta validar antes de executar. Nunca
  prove escrita contra banco real do dono.
- Recusa indevida: valide a consulta isolada e confira qual regra do
  parser barrou. Palavra de escrita dentro de texto literal ou de nome
  de coluna nao e comando, e recusar por isso e defeito do parser.
- Sinais no ar: a conferencia horaria de disponibilidade abre issue
  quando a demonstracao cai, e ela so fecha depois da recuperacao
  conferida ao vivo. Erros e Core Web Vitals ficam guardados no
  proprio aparelho em window.__observabilidadeUi, sem envio externo.
  Onde olhar: Actions, issue de alerta e releases do repo. Nenhum
  servico pago de observabilidade entra aqui: Actions, Pages e o
  registro local dao conta, com custo zero declarado.

## Mitigacao

- Escrita confirmada: desligue o servidor no cliente MCP, preserve a
  auditoria sem editar, siga INCIDENT-RESPONSE.md e so volte com
  correcao nas duas cercas, parser e authorizer do banco, mais teste
  de regressao para a forma exata que passou.
- Banco errado na configuracao do dono: corrija a configuracao e
  reinicie o servidor. Nenhuma ferramenta troca o banco em tempo de
  execucao, e o arquivo continua aberto em mode=ro.
- Caso vencido: renove a base por python scripts/update_caso.py,
  revise fonte e validade, sincronize a demonstracao com
  python scripts/sync_demo_data.py e publique os dois juntos.
- Auditoria com SQL em claro: pare de compartilhar o arquivo, trate
  como dado exposto e corrija src/somente_leitura_mcp/auditoria.py
  com teste provando registro sem SQL e sem valor de linha.

## Rollback

Nao ha migracao nem estado externo para desfazer: voltar significa
reinstalar o pacote ou o commit anterior e subir o servidor de novo
apontando para o mesmo banco. No Pages, a demonstracao retorna ao
commit anterior junto com a base do caso e a validade dela, como
descreve docs/ROLLBACK.md. Uma negacao nova de escrita nunca e
desfeita por rollback: se ela e a correcao, permanece, ainda que uma
consulta antiga deixe de passar.

## Subida e verificacao de saude

Considera-se saudavel somente com a suite pytest verde, frescor e
dados conferidos pelos scripts do repo, saude respondendo banco e
validade, SELECT de teste devolvendo linhas, escrita de teste negada
pelo parser e pelo authorizer, e demonstracao respondendo HTTP 200
sem erro no console. A atestacao da release se verifica pelo script
scripts/verificar-atestacao.sh.

## Limiares do SLO

Os limiares vivem em docs/SLO.md: parser e leitura legitima com p95
abaixo de 300 ms na conferencia local, sem rede, e demonstracao com
99% das verificacoes horarias do mes, ou seja, 1% de orcamento de
erro. A queima desse orcamento, calculada por
scripts/taxa_de_queima.py em janelas multiplas, manda na urgencia:
6 ou mais em 24 h com 1 h vira incidente e corrige na mesma passada;
3 ou mais em 72 h com 6 h vira correcao priorizada; 1 ou mais em
30 dias com 72 h manda revisar o orcamento. Janela longa mostra o
gasto, janela curta mostra que ele segue acontecendo. Escrita aceita
fica fora dessa conta: e incidente de seguranca imediato, ainda que a
disponibilidade esteja perfeita.

## Metricas por tipo de superficie

Por stdio local nao existe rota, fila nem servico em rede para medir:
inventar metrica de servidor seria ficcao. O que vale aqui e a
disponibilidade da demonstracao, o CI do HEAD, os Core Web Vitals do
aparelho e a auditoria sem SQL. Sem servico proprio em rede, tracing
distribuido e superficie inexistente.

## Escalacao e contato

Responsavel: ManoelVictorD. Duvida de uso e recusa indevida vao para
issue pelo template do repo (SUPPORT.md), nunca com SQL real ou nome
de tabela sensivel. Suspeita de escrita indevida vai pelo canal
privado do SECURITY.md, seguindo INCIDENT-RESPONSE.md. Depois do
incidente, registro sem culpa com linha do tempo, impacto, causa
raiz, o que a deteccao viu e o que escapou, correcao com dono e prazo
e a licao transformada em teste.
