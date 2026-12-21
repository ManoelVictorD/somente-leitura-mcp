# ADR 0001: leitura por construção, gramática estreita

Contexto: confiar no rótulo somente leitura é a falha do caso CVE-2026-154815. Conferir só o prefixo da consulta deixa SELECT INTO e DML dentro de CTE passarem. Aceitar toda a gramática de cada banco transforma cada dialeto em exceção para auditar.

Decisão: tokenizar de verdade, aceitar só SELECT, WITH terminando em SELECT ou VALUES, uma instrução por vez, negar INTO, DDL e DML em qualquer posição, e travar o banco com mode=ro, query_only e authorizer. Literal com prefixo, citação por dólar e comentário executável ficam fora da gramática.

Consequência: consulta legítima exótica pode ser recusada e o dono reescreve na forma comum. Em troca, cada recusa tem motivo estável e teste nomeado na suíte de bypass.
