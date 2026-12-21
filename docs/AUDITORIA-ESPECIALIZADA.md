# Auditoria especializada: AUD-01 a AUD-09 (baseline A98 a A106)

Nascimento em 21/12/2026. Cada auditor com veredito PASSA ou N/A por superfície inexistente justificada. Auditor que reprova corrige na mesma passada e reverifica, nunca só informa.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design e personalidade | PASSA | Identidade sala de leitura em papel creme, musgo e ferrugem, trilho lateral e título serifado, tokens em `docs/styles.css`, `docs/DESIGN.md` |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440x900, tablet 768x1024 e mobile 390x844 olhados, zero sobreposição, corte ou overflow, baselines versionadas |
| AUD-03 UX e navegação | PASSA | Tarefa principal é testar o parser: presets de bypass em um toque, formulário curto, veredito com passos na ordem do servidor |
| AUD-04 Acessibilidade e performance visual | PASSA | Axe zero critical e serious, foco visível, alvo de toque de 44px, aria-live no veredito, orçamento de bytes medido |
| AUD-05 Front-end | PASSA | Sem innerHTML, texto por textContent, estados completos, console zero, interface abaixo de 500 linhas por arquivo |
| AUD-06 Back-end | PASSA | Leitura só no servidor: tokenização, gramática fechada, palavra proibida em qualquer posição, mode=ro com authorizer e tetos, suíte de bypass nomeada |
| AUD-07 Full-stack | PASSA | E2E MCP real por stdio, simulador com as mesmas recusas, base sincronizada entre pacote e demonstração |
| AUD-08 Arsenal e referências | PASSA | Tabela referência, decisão e evidência em `docs/ARSENAL-2026-12-21.md` |
| AUD-09 Cético independente | PASSA | Segunda verificação tentando desprovar cada PASSA: bypass novos tentados contra o parser, screenshots olhados, CI do HEAD ao vivo |

## Passada cética independente: 21/12/2026

Tentativas de desprova: SELECT INTO, DML em CTE com RETURNING, segunda instrução, comentário executável, literal com prefixo, função que sai do banco, trava de linha, palavra proibida em literal como dado. Todas tratadas pelos testes nomeados na matriz. Divergência aberta: nenhuma conhecida no nascimento.
