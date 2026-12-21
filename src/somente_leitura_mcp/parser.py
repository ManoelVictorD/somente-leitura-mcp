"""Parser somente leitura por construção: aceita leitura, nega escrita.

O modo somente leitura do Apache IoTDB MCP Server (CVE-2026-154815,
registrado em 19/12/2026) não barrava ``SELECT ... INTO``: o rótulo
dizia leitura, a gramática permitia escrita. Aqui a garantia não é um
rótulo nem uma lista de prefixos. A consulta é tokenizada de verdade
(texto entre aspas, identificador citado e comentário são tokens
próprios, nunca palavra-chave disfarçada) e só passa se for uma única
instrução de leitura (SELECT, WITH terminando em SELECT ou VALUES)
sem nenhuma palavra de escrita em posição alguma: INTO, DDL e DML
são negados dentro de CTE, subconsulta, comentário aninhado ou
qualquer outro esconderijo. Palavra proibida dentro de literal de
texto ou de identificador citado é dado, não comando, e passa.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

CONSULTA_MAXIMA = 8_000
TOKENS_MAXIMOS = 2_000

INICIOS_LEITURA = {"SELECT", "WITH", "VALUES"}

# Escrita e administração, negadas em qualquer posição da instrução.
PROIBIDAS = {
    "INTO",
    "INSERT",
    "UPDATE",
    "DELETE",
    "MERGE",
    "UPSERT",
    "REPLACE",
    "CREATE",
    "ALTER",
    "DROP",
    "TRUNCATE",
    "GRANT",
    "REVOKE",
    "PRAGMA",
    "ATTACH",
    "DETACH",
    "VACUUM",
    "ANALYZE",
    "REINDEX",
    "CALL",
    "EXEC",
    "EXECUTE",
    "COPY",
    "LOCK",
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "SAVEPOINT",
    "RELEASE",
    "SET",
    "RESET",
    "CHECKPOINT",
    "CLUSTER",
    "COMMENT",
    "DO",
    "HANDLER",
    "LOAD",
    "OUTFILE",
    "DUMPFILE",
    "RETURNING",
    "CONFLICT",
    "TEMP",
    "TEMPORARY",
    "TRIGGER",
    "INDEX",
    "VIEW",
    "TABLE",
    "DATABASE",
    "SCHEMA",
    "ROLE",
    "USER",
    "OWNER",
    "SECURITY",
    "DEFINER",
    "INVOKER",
    "GENERATED",
    "ALWAYS",
    "IDENTITY",
    "SEQUENCE",
    "EXTENSION",
    "FUNCTION",
    "PROCEDURE",
    "RULE",
    "POLICY",
    "PUBLICATION",
    "SUBSCRIPTION",
    "SERVER",
    "PREPARE",
    "DEALLOCATE",
    "DECLARE",
    "FETCH",
    "MOVE",
    "CLOSE",
    "LISTEN",
    "NOTIFY",
    "UNLISTEN",
    "DISCARD",
    "REFRESH",
    "IMPORT",
}

# Funções que leem ou escrevem fora do banco, negadas pelo nome.
FUNCOES_PROIBIDAS = {
    "LOAD_EXTENSION",
    "READFILE",
    "WRITEFILE",
    "EDIT",
    "FTS3_TOKENIZER",
    "PG_READ_FILE",
    "PG_LS_DIR",
    "PG_LOGDIR_LS",
    "LO_IMPORT",
    "LO_EXPORT",
    "DBLINK",
    "DBLINK_EXEC",
    "XP_CMDSHELL",
    "OPENROWSET",
    "OPENDATASOURCE",
}

# Tabelas internas permitidas para inspeção de esquema; o resto do
# espaço sqlite_ é negado.
INTERNAS_PERMITIDAS = {"SQLITE_MASTER", "SQLITE_SCHEMA"}


class EscritaRecusada(ValueError):
    """Consulta recusada pelo parser, com motivo seguro para mostrar."""


@dataclass(frozen=True)
class Token:
    tipo: str  # palavra, texto, identificador, numero, simbolo, parametro
    valor: str
    posicao: int


def _eh_inicio_palavra(c: str) -> bool:
    return c == "_" or c.isalpha()


def _eh_parte_palavra(c: str) -> bool:
    return c == "_" or c == "$" or c.isalnum()


def tokenizar(sql: str) -> list[Token]:
    """Tokeniza SQL sem interpretar: literal e citado viram token próprio."""
    if not isinstance(sql, str) or not sql.strip():
        raise EscritaRecusada("consulta vazia recusada")
    if len(sql) > CONSULTA_MAXIMA:
        raise EscritaRecusada("consulta acima do teto de caracteres")
    for c in sql:
        if c in "\n\r\t":
            continue
        if unicodedata.category(c) in {"Cc", "Cf", "Cs"}:
            raise EscritaRecusada("caractere de controle ou invisível na consulta recusado")
    tokens: list[Token] = []
    i, n = 0, len(sql)
    while i < n:
        c = sql[i]
        if c.isspace():
            i += 1
            continue
        if sql.startswith("--", i) and (i + 2 >= n or sql[i + 2].isspace()):
            fim = sql.find("\n", i)
            i = n if fim < 0 else fim + 1
            continue
        if sql.startswith("#", i):
            fim = sql.find("\n", i)
            i = n if fim < 0 else fim + 1
            continue
        if sql.startswith("/*", i):
            # Comentário de bloco do MySQL executa o conteúdo: nunca passa.
            if sql.startswith("/*!", i) or sql.startswith("/*+", i):
                raise EscritaRecusada("comentário executável recusado")
            fim = sql.find("*/", i + 2)
            if fim < 0:
                raise EscritaRecusada("comentário de bloco sem fechamento recusado")
            i = fim + 2
            continue
        if c == "'":
            j = i + 1
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        j += 2
                        continue
                    break
                if sql[j] == "\\":
                    raise EscritaRecusada("escape com barra invertida em literal recusado")
                j += 1
            if j >= n:
                raise EscritaRecusada("literal de texto sem fechamento recusado")
            tokens.append(Token("texto", sql[i : j + 1], i))
            i = j + 1
            continue
        if c in '"`':
            fim = sql.find(c, i + 1)
            if fim < 0:
                raise EscritaRecusada("identificador citado sem fechamento recusado")
            tokens.append(Token("identificador", sql[i + 1 : fim], i))
            i = fim + 1
            continue
        if c == "[":
            fim = sql.find("]", i + 1)
            if fim < 0:
                raise EscritaRecusada("identificador entre colchetes sem fechamento recusado")
            tokens.append(Token("identificador", sql[i + 1 : fim], i))
            i = fim + 1
            continue
        if c == "$":
            raise EscritaRecusada("cifrão recusado: citação por dólar e parâmetro nomeado fora da gramática")
        if c == "?":
            tokens.append(Token("parametro", "?", i))
            i += 1
            continue
        if c.isdigit() or (c == "." and i + 1 < n and sql[i + 1].isdigit()):
            j = i
            while j < n and (sql[j].isdigit() or sql[j] in ".eE+-xXa-fA-F"):
                if sql[j] in "+-" and sql[j - 1] not in "eE":
                    break
                j += 1
            tokens.append(Token("numero", sql[i:j], i))
            i = j
            continue
        if _eh_inicio_palavra(c):
            j = i
            while j < n and _eh_parte_palavra(sql[j]):
                j += 1
            palavra = sql[i:j]
            # Prefixo de literal (E'...', B'...', X'...', N'...') esconde
            # escape: recusado, literal comum já cobre a leitura.
            if j < n and sql[j] == "'" and len(palavra) == 1:
                raise EscritaRecusada("literal com prefixo recusado: use literal comum")
            tokens.append(Token("palavra", palavra, i))
            i = j
            continue
        tokens.append(Token("simbolo", c, i))
        i += 1
        if len(tokens) > TOKENS_MAXIMOS:
            raise EscritaRecusada("consulta acima do teto de tokens")
    if len(tokens) > TOKENS_MAXIMOS:
        raise EscritaRecusada("consulta acima do teto de tokens")
    if not tokens:
        raise EscritaRecusada("consulta sem instrução recusada")
    return tokens


@dataclass(frozen=True)
class Veredito:
    sql_limpo: str
    inicio: str
    parametros: int
    tabelas_citadas: tuple[str, ...]


def validar_consulta(sql: str) -> Veredito:
    """Uma instrução de leitura ou recusa. Não executa nada."""
    tokens = tokenizar(sql)
    # Ponto e vírgula só como último token: instrução única.
    corpo = tokens[:-1] if tokens[-1].tipo == "simbolo" and tokens[-1].valor == ";" else tokens
    if any(t.tipo == "simbolo" and t.valor == ";" for t in corpo):
        raise EscritaRecusada("mais de uma instrução recusada: uma consulta por vez")
    if not corpo:
        raise EscritaRecusada("consulta sem instrução recusada")
    primeira = corpo[0]
    if primeira.tipo != "palavra" or primeira.valor.upper() not in INICIOS_LEITURA:
        raise EscritaRecusada("só leitura: a consulta precisa começar com SELECT, WITH ou VALUES")
    inicio = primeira.valor.upper()

    profundidade = 0
    leitura_principal = inicio in {"SELECT", "VALUES"}
    tabelas: list[str] = []
    parametros = 0
    anterior: Token | None = None
    for indice, token in enumerate(corpo):
        if token.tipo == "simbolo" and token.valor == "(":
            profundidade += 1
        elif token.tipo == "simbolo" and token.valor == ")":
            profundidade -= 1
            if profundidade < 0:
                raise EscritaRecusada("parêntese fechando sem abrir recusado")
        elif token.tipo == "parametro":
            parametros += 1
        elif token.tipo == "palavra":
            palavra = token.valor.upper()
            if palavra in PROIBIDAS:
                raise EscritaRecusada(f"palavra de escrita ou administração recusada em qualquer posição: {palavra}")
            if palavra.startswith("PRAGMA_") or palavra.startswith("PG_") and palavra in FUNCOES_PROIBIDAS:
                raise EscritaRecusada(f"função administrativa recusada: {palavra}")
            proximo = corpo[indice + 1] if indice + 1 < len(corpo) else None
            if palavra in FUNCOES_PROIBIDAS and proximo is not None and proximo.valor == "(":
                raise EscritaRecusada(f"função que sai do banco recusada: {palavra}")
            if palavra.startswith("SQLITE_") and palavra not in INTERNAS_PERMITIDAS:
                raise EscritaRecusada(f"tabela interna recusada: {palavra}")
            if (
                palavra == "FOR"
                and proximo is not None
                and proximo.valor.upper()
                in {
                    "UPDATE",
                    "SHARE",
                    "NO",
                    "KEY",
                }
            ):
                raise EscritaRecusada("trava de linha (FOR UPDATE e afins) recusada: leitura não trava")
            if profundidade == 0 and palavra in {"SELECT", "VALUES"}:
                leitura_principal = True
            if anterior is not None and anterior.tipo == "palavra" and anterior.valor.upper() in {"FROM", "JOIN"}:
                tabelas.append(token.valor)
        elif token.tipo == "identificador":
            if anterior is not None and anterior.tipo == "palavra" and anterior.valor.upper() in {"FROM", "JOIN"}:
                tabelas.append(token.valor)
        anterior = token
    if profundidade != 0:
        raise EscritaRecusada("parêntese sem fechamento recusado")
    if not leitura_principal:
        raise EscritaRecusada("WITH precisa terminar em SELECT ou VALUES de leitura")
    sql_limpo = sql.strip()
    if sql_limpo.endswith(";"):
        sql_limpo = sql_limpo[:-1].rstrip()
    return Veredito(
        sql_limpo=sql_limpo,
        inicio=inicio,
        parametros=parametros,
        tabelas_citadas=tuple(dict.fromkeys(tabelas)),
    )
