"""Modelos fechados dos argumentos das ferramentas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

CHAVES_PUBLICAS = ("caso_cve", "limites_leitura", "checklist_leitura", "recusas")


class PedidoConsulta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sql: str = Field(min_length=1, max_length=8_000)
    parametros: list[Any] = Field(default_factory=list, max_length=50)
    limite: int = Field(default=50, ge=1, le=200)


class PedidoTabela(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nome: str = Field(min_length=1, max_length=128)
