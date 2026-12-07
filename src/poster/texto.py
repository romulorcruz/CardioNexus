"""Texto do pôster: preenche {fatos}, numera [@citações] e quebra **negrito** em trechos."""
from __future__ import annotations

import re

from src.poster import bib as B

_CIT = re.compile(r"\[(@[^\]]+)\]")
_FATO = re.compile(r"\{(\w+)\}")


class Redator:
    """Uma instância por pôster: a numeração das citações segue a ordem de chamada de `__call__`,
    então os textos devem ser pedidos na ordem de leitura."""

    def __init__(self, fatos: dict[str, str], referencias: dict[str, dict]):
        self.fatos = fatos
        self.refs = referencias
        self.ordem: list[str] = []
        self.fatos_usados: set[str] = set()

    def _citar(self, m: re.Match) -> str:
        nums = []
        for chave in (c.strip().lstrip("@") for c in m.group(1).split(";")):
            if chave not in self.refs:
                raise KeyError(f"citação [@{chave}] ausente de poster/referencias.bib")
            if chave not in self.ordem:
                self.ordem.append(chave)
            nums.append(str(self.ordem.index(chave) + 1))
        return "[" + ", ".join(nums) + "]"

    def _fato(self, m: re.Match) -> str:
        nome = m.group(1)
        if nome not in self.fatos:
            raise KeyError(f"{{{nome}}} não está em poster/fatos.json")
        self.fatos_usados.add(nome)
        return self.fatos[nome]

    def __call__(self, s: str) -> str:
        return _CIT.sub(self._citar, _FATO.sub(self._fato, s))

    def lista_referencias(self) -> list[str]:
        return [f"[{i}] {B.vancouver_curta(self.refs[k])}" for i, k in enumerate(self.ordem, 1)]


def trechos(s: str) -> list[tuple[str, bool]]:
    """'**Fonte.** texto' -> [('Fonte. ', True), ('texto', False)]."""
    partes = s.split("**")
    if len(partes) % 2 == 0:
        raise ValueError(f"'**' sem par em: {s[:60]}")
    return [(p, i % 2 == 1) for i, p in enumerate(partes) if p]
