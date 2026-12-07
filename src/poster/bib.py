"""Leitura mínima de BibTeX (poster/referencias.bib) e formatação Vancouver curta.

Sem dependência externa: cobre `@tipo{chave, campo = {valor}, ...}` com chaves aninhadas,
que é o que o arquivo do pôster usa.
"""
from __future__ import annotations

import re
from pathlib import Path

_ENTRADA = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.S)


def _bloco(txt: str, i: int) -> tuple[str, int]:
    """Conteúdo entre a chave aberta em txt[i-1] e a chave que a fecha."""
    nivel, j = 1, i
    while nivel:
        nivel += {"{": 1, "}": -1}.get(txt[j], 0)
        j += 1
    return txt[i:j - 1], j


def _campos(corpo: str) -> dict[str, str]:
    campos, i = {}, 0
    for m in re.finditer(r"(\w+)\s*=\s*\{", corpo):
        if m.start() < i:
            continue
        valor, i = _bloco(corpo, m.end())
        campos[m.group(1).lower()] = re.sub(r"\s+", " ", valor.strip())
    return campos


def ler(caminho: Path) -> dict[str, dict]:
    txt = "\n".join(l for l in caminho.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("%"))
    out = {}
    for m in _ENTRADA.finditer(txt):
        corpo, _ = _bloco(txt, m.start() + m.group(0).index("{") + 1)
        corpo = corpo.split(",", 1)[1]  # descarta a chave da entrada
        out[m.group(2)] = {"_tipo": m.group(1).lower(), **_campos(corpo)}
    return out


def _autor(a: str) -> str:
    a = a.strip()
    if a.startswith("{") and a.endswith("}"):
        return a[1:-1]
    sobrenome, _, nomes = a.partition(",")
    iniciais = "".join(p[0] for p in re.split(r"[\s.\-]+", nomes) if p)
    return f"{sobrenome.strip()} {iniciais}".strip()


def vancouver_curta(e: dict) -> str:
    """'Oliveira GMM et al. Arq Bras Cardiol. 2024;121(2).' (primeiro autor + et al.)."""
    autores = [x for x in e.get("author", "").split(" and ") if x.strip()]
    quem = _autor(autores[0]) + (" et al." if len(autores) > 1 else ".") if autores else ""
    if e["_tipo"] != "article":
        return f"{quem} {e.get('title', '')}.".strip()
    fonte = e.get("shortjournal") or e.get("journal", "")
    vol = e.get("volume", "")
    if e.get("number"):
        vol += f"({e['number']})"
    pag = e.get("pages", "").replace("--", "–")
    loc = f"{e.get('year', '')};{vol}" if vol else e.get("year", "")
    if pag:
        loc += f":{pag}"
    return f"{quem} {fonte}. {loc}."
