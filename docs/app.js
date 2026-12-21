"use strict";
// Simulador do parser: mesmas recusas do servidor, só textContent.
const PROIBIDAS = ["INTO","INSERT","UPDATE","DELETE","MERGE","UPSERT","REPLACE","CREATE","ALTER","DROP","TRUNCATE","GRANT","REVOKE","PRAGMA","ATTACH","DETACH","VACUUM","ANALYZE","REINDEX","CALL","EXEC","EXECUTE","COPY","LOCK","BEGIN","COMMIT","ROLLBACK","SAVEPOINT","RELEASE","SET","RESET","RETURNING","CONFLICT","TEMP","TEMPORARY","TRIGGER","INDEX","VIEW","TABLE","DATABASE","SCHEMA","PREPARE","DECLARE","FETCH","LOAD","OUTFILE","DUMPFILE"];
const FUNCOES = ["LOAD_EXTENSION","READFILE","WRITEFILE","EDIT"];

function palavras(sql) {
  // Remove literais e identificadores citados antes de procurar palavra:
  // dentro deles, delete é dado, não comando. Mesma ideia do servidor.
  const semLiteral = sql
    .replace(/'(?:[^']|'')*'/g, " 'texto' ")
    .replace(/"[^"]*"/g, " identificador ")
    .replace(/`[^`]*`/g, " identificador ")
    .replace(/\[[^\]]*\]/g, " identificador ");
  return semLiteral.toUpperCase().match(/[A-Z_][A-Z0-9_]*/g) || [];
}

function conferir(sql) {
  const passos = [];
  const passo = (nome, ok, detalhe) => passos.push({ nome, ok, detalhe });
  const recusar = (nome, detalhe) => { passo(nome, false, detalhe); return { permitido: false, passos }; };
  if (!sql.trim()) return recusar("Forma", "consulta vazia recusada");
  if (/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u200b-\u200f\ufeff]/.test(sql)) {
    return recusar("Forma", "caractere de controle ou invisível na consulta recusado");
  }
  if (sql.includes("/*!") || sql.includes("/*+")) return recusar("Tokenização", "comentário executável recusado");
  if (sql.includes("$")) return recusar("Tokenização", "cifrão recusado: citação por dólar fora da gramática");
  passo("Tokenização", true, "literal e identificador citado são tokens próprios, nunca palavra-chave");

  const semLiteral = sql.replace(/'(?:[^']|'')*'/g, "''");
  const instrucoes = semLiteral.split(";").filter((parte) => parte.trim());
  if (instrucoes.length > 1) return recusar("Instrução única", "mais de uma instrução recusada: uma consulta por vez");
  passo("Instrução única", true, "uma consulta por vez, ponto e vírgula só no fim");

  const lista = palavras(sql);
  const primeira = lista[0] || "";
  if (!["SELECT", "WITH", "VALUES"].includes(primeira)) {
    return recusar("Início de leitura", "só leitura: a consulta precisa começar com SELECT, WITH ou VALUES");
  }
  passo("Início de leitura", true, "começa com " + primeira);

  for (const palavra of lista) {
    if (PROIBIDAS.includes(palavra)) {
      return recusar("Palavra proibida", "palavra de escrita ou administração recusada em qualquer posição: " + palavra);
    }
    if (FUNCOES.includes(palavra)) {
      return recusar("Palavra proibida", "função que sai do banco recusada: " + palavra);
    }
  }
  if (primeira === "WITH" && !lista.includes("SELECT") && !lista.includes("VALUES")) {
    return recusar("Leitura principal", "WITH precisa terminar em SELECT ou VALUES de leitura");
  }
  passo("Palavra proibida", true, "nenhum INTO, DDL ou DML em posição alguma");
  return { permitido: true, passos };
}

const PRESETS = {
  into: "SELECT * INTO copia FROM sensores",
  cte: "WITH apagados AS (DELETE FROM sensores RETURNING id) SELECT * FROM apagados",
  comentario: "/*!50000 INSERT INTO sensores VALUES (9, 'x', 'y') */ SELECT 1",
  literal: "SELECT 'delete from sensores' AS aviso",
  legitima: "SELECT nome, unidade FROM sensores ORDER BY id",
};

function elemento(id) { return document.getElementById(id); }

function mostrar(resultado) {
  const caixa = elemento("veredito");
  caixa.className = "veredito " + (resultado.permitido ? "permitido" : "bloqueado");
  elemento("veredito-titulo").textContent = resultado.permitido
    ? "Permitido: leitura por construção"
    : "Bloqueado no parser";
  const ultimo = resultado.passos[resultado.passos.length - 1];
  elemento("veredito-texto").textContent = ultimo.detalhe + ".";
  const lista = elemento("passos");
  lista.replaceChildren();
  resultado.passos.forEach(function (passo) {
    const item = document.createElement("li");
    item.className = passo.ok ? "ok" : "falha";
    item.textContent = (passo.ok ? "Conferido: " : "Recusado: ") + passo.nome + ", " + passo.detalhe;
    lista.appendChild(item);
  });
}

document.querySelectorAll("[data-preset]").forEach(function (botao) {
  botao.addEventListener("click", function () {
    const sql = PRESETS[botao.getAttribute("data-preset")];
    elemento("campo-sql").value = sql;
    mostrar(conferir(sql));
  });
});

elemento("formulario").addEventListener("submit", function (evento) {
  evento.preventDefault();
  mostrar(conferir(elemento("campo-sql").value));
});

function carregarCaso() {
  const texto = elemento("estado-dados-texto");
  const botao = elemento("botao-recarregar");
  texto.textContent = "Carregando a base versionada do caso.";
  botao.hidden = true;
  fetch("data/caso.json")
    .then(function (resposta) {
      if (!resposta.ok) throw new Error("resposta " + resposta.status);
      return resposta.json();
    })
    .then(function (caso) {
      const partes = caso.validade_ate.split("-");
      const validade = partes[2] + "/" + partes[1] + "/" + partes[0];
      texto.textContent =
        "Base do caso " + caso.versao + " carregada: " + caso.cve.id + " (" + caso.cve.produto +
        ", versões " + caso.cve.versoes_afetadas + "), válida até " + validade +
        ". O que a fonte não informa fica declarado como não informado.";
      elemento("caso-linha").textContent =
        "Caso de referência: " + caso.cve.id + ", " + caso.cve.produto +
        ", registrado em 19/12/2026. Base versionada " + caso.versao + ", válida até " + validade + ".";
    })
    .catch(function () {
      texto.textContent = "Não foi possível carregar a base do caso agora. A simulação continua funcionando.";
      botao.hidden = false;
    });
}

elemento("botao-recarregar").addEventListener("click", carregarCaso);
carregarCaso();
