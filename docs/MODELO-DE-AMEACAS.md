# Modelo de ameaças, resumo

O modelo completo fica em `THREAT-MODEL.md` na raiz, com tabela de ameaça, controle e teste e o canário A49. Resumo: quem chama é não confiável, o banco é do dono, o parser aceita só leitura e nega INTO, DDL e DML em qualquer posição, o banco abre mode=ro com authorizer, tetos declarados, auditoria sem SQL nem resultado.
