"""Validação do pôster gerado contra os agregados (mesma lógica do src/dashboard/validar.py).

Confere: (1) cada gráfico tem exatamente os valores de outputs/agregados; (2) todo percentual
ou número com milhar no texto vem de um fato ou de um rótulo de gráfico (nenhum número digitado);
(3) não sobrou marcação ({fato}, [@chave], **) nem texto de exemplo do template (XX, "Título do
trabalho", "Autores"); (4) as referências listadas são as citadas.
    uv run --with-requirements requirements.txt python -I src/poster/validar.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pptx import Presentation

if __package__ in (None, ""):  # execução direta: python -I src/poster/<mod>.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src import config as C
from src.poster import dados
from src.poster.build import NOME

NUMERO = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+%")
RESTOS = re.compile(r"\{\w+\}|\[@|\*\*|\bXX\b|Título do trabalho|^Autores$|^Instituições$", re.M)


def _textos(prs) -> list[str]:
    out = []
    for sh in prs.slides[0].shapes:
        if sh.has_text_frame:
            out.append(sh.text_frame.text)
    return out


def main() -> int:
    pptx = C.POSTER_OUT / f"{NOME}.pptx"
    prs = Presentation(pptx)
    erros = []
    figs = dados.figuras()
    rotulos_graficos = set()

    graficos = {sh.name.removeprefix("Gráfico "): sh.chart for sh in prs.slides[0].shapes if sh.has_chart}
    if set(graficos) != set(figs):
        erros.append(f"gráficos no pôster {sorted(graficos)} ≠ figuras.json {sorted(figs)}")
    for nome, fig in figs.items():
        if nome not in graficos:
            continue
        esperadas = dados.series(fig)
        series = list(graficos[nome].plots[0].series)
        cats = list(graficos[nome].plots[0].categories)
        if cats != [c["rotulo"] for c in fig["categorias"]]:
            erros.append(f"{nome}: categorias {cats}")
        for esp, ser in zip(esperadas, series):
            if [round(v, 9) for v in ser.values] != [round(v, 9) for v in esp["valores"]]:
                erros.append(f"{nome}/{esp['nome']}: valores do gráfico diferem do CSV")
            rotulos_graficos |= set(esp["textos"])

    fatos = json.loads((C.POSTER_OUT / "poster_fatos.json").read_text(encoding="utf-8"))
    permitidos = set(rotulos_graficos)
    for v in fatos["fatos"].values():
        permitidos |= set(NUMERO.findall(v)) | {v}
    texto = "\n".join(_textos(prs))
    for n in sorted(set(NUMERO.findall(texto))):
        if n not in permitidos:
            erros.append(f"número no texto sem fato de origem: {n}")
    for m in sorted(set(RESTOS.findall(texto))):
        erros.append(f"marcação ou texto de exemplo restante: {m!r}")

    refs = [l for l in texto.splitlines() if re.match(r"\[\d+\] ", l)]
    if len(refs) != len(fatos["citadas"]):
        erros.append(f"{len(refs)} referências listadas para {len(fatos['citadas'])} citadas")

    for e in erros:
        print("FALHA:", e)
    print(f"Pôster: {'OK' if not erros else f'{len(erros)} falha(s)'} — {len(graficos)} gráficos, "
          f"{len(fatos['fatos'])} fatos, {len(refs)} referências")
    return len(erros)


if __name__ == "__main__":
    raise SystemExit(main())
