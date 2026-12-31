# Privacidade

Este servidor roda na máquina do dono e não envia dado para serviço nenhum. Não há telemetria, conta, cookie ou rastreamento. A auditoria guarda veredito e resumo do caminho, nunca conteúdo.

A auditoria opcional guarda veredito, ferramenta, motivo, resumo SHA-256 do caminho e bytes lidos. Conteúdo de arquivo nunca é guardado. O arquivo de auditoria, quando ligado pelo dono, fica onde ele apontar, com permissão 0600.

A demonstração pública é página estática que carrega a base versionada do caso do próprio site. Ela não recebe arquivo, não manda formulário para servidor e não guarda nada no navegador.

## Operador segundo instruções do controlador: 31/12/2026

Com banco de cliente contendo dado pessoal, o dono do banco é
controlador e quem opera o servidor é operador, nos termos do
artigo 39 da LGPD. A instrução por operação está em
`docs/INSTRUCOES-CONTROLADOR.md`; a gramática somente leitura e a
auditoria sem consulta em claro são as medidas que sustentam a
instrução.
