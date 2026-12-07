"""Gera o pôster A0 sobre o template do Study-a-thon 2026.

    uv run --with-requirements requirements.txt python -I src/poster/build.py

Entradas: poster/conteudo.json (texto), poster/fatos.json (números), poster/figuras.json (gráficos),
poster/referencias.bib, o template .pptx e outputs/agregados/*.csv.
Saídas em outputs/poster/: CardioNexus_poster_A0.pptx, .pdf (se houver LibreOffice),
poster_texto.md (texto final, para revisão) e poster_fatos.json (números usados).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from pptx import Presentation

if __package__ in (None, ""):  # execução direta: python -I src/poster/<mod>.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src import config as C
from src.poster import bib, dados, graficos
from src.poster import layout as L
from src.poster.ooxml import escrever, ligar, nova_caixa, posicionar, remover
from src.poster.texto import Redator, trechos

NOME = "CardioNexus_poster_A0"
SOFFICE = [shutil.which("soffice"), r"C:\Program Files\LibreOffice\program\soffice.com",
           "/Applications/LibreOffice.app/Contents/MacOS/soffice"]


def _par(s: str, sz: float, clr: str = "tx1", depois: float = 0, negrito: bool = False) -> dict:
    return {"trechos": [(t, {"sz": sz, "b": b or negrito, "clr": clr}) for t, b in trechos(s)], "depois": depois}


def _pars(lista: list[str], sz: float, **kw) -> list[dict]:
    pars = [_par(s, sz, depois=L.ESPACO["paragrafo"], **kw) for s in lista]
    pars[-1]["depois"] = 0
    return pars


def montar(saida: Path) -> dict:
    """Escreve o .pptx e devolve o registro do que entrou (texto final, fatos, referências)."""
    cont = json.loads((C.POSTER_CFG / "conteudo.json").read_text(encoding="utf-8"))
    fatos = dados.fatos()
    refs = bib.ler(C.POSTER_CFG / "referencias.bib")
    figs = dados.figuras()
    r = Redator(fatos, refs)  # pedir textos na ordem de leitura: numera as citações
    prs = Presentation(C.POSTER_TEMPLATE)
    slide = prs.slides[0]
    caixa = {k: next(s for s in slide.shapes if s.name == v)._element for k, v in L.CAIXA.items()}
    molde = caixa["molde"]
    registro: dict[str, list[str]] = {}

    def anota(secao, *textos):
        registro.setdefault(secao, []).extend(textos)

    # cabeçalho
    cab = cont["cabecalho"]
    escrever(caixa["rotulo"], [{"trechos": [(r(cab["rotulo"]), {"sz": L.PT["rotulo"], "b": True, "clr": "accent2", "spc": 300})]}])
    escrever(caixa["titulo"], [_par(r(cab["titulo"]), L.PT["titulo"], negrito=True, clr="bg1", depois=8),
                               _par(r(cab["subtitulo"]), L.PT["subtitulo_poster"], clr="bg2")])
    afil = cab["afiliacao"] if isinstance(cab["afiliacao"], list) else [cab["afiliacao"]]  # uma instituição por linha
    escrever(caixa["autores"], [_par(r(cab["autores"]), L.PT["autores"], clr="bg1", depois=4)]
             + [_par(r(a), L.PT["afiliacao"], clr="bg2") for a in afil])
    anota("Cabeçalho", cab["rotulo"], cab["titulo"], cab["subtitulo"], cab["autores"], *afil)

    # mensagem principal
    msg = cont["mensagem_principal"]
    t = r(msg["texto"])
    escrever(caixa["mensagem"], [_par(msg["rotulo"], L.PT["msg_rotulo"], "accent2", 6, negrito=True),
                                 _par(t, L.PT["msg"], negrito=True, depois=6)]
                       + ([_par(r(msg["ressalva"]), L.PT["msg_ressalva"], "dk2")] if msg.get("ressalva") else []))
    anota("Mensagem principal", t, *([r(msg["ressalva"])] if msg.get("ressalva") else []))

    # 1-3
    textos = [r(s) for s in cont["contexto"]]
    escrever(caixa["contexto"], _pars(textos, L.PT["corpo"]))
    anota("1 Contexto", *textos)

    perg = cont["pergunta"]
    t = r(perg["texto"])
    pars = [_par(t, L.PT["corpo"], depois=L.ESPACO["paragrafo"])]
    for rot, txt in perg["picot"]:
        pars.append({"trechos": [(rot + " ", {"sz": L.PT["picot"], "b": True, "clr": "accent2"}),
                                 (r(txt), {"sz": L.PT["picot"]})], "depois": L.ESPACO["picot"]})
    escrever(caixa["pergunta"], pars)
    anota("2 Pergunta de pesquisa", t, *[f"{a} {b}" for a, b in perg["picot"]])

    textos = [r(s) for s in cont["metodos"]]
    escrever(caixa["metodos"], _pars(textos, L.PT["corpo"]))
    anota("3 Dados e métodos", *textos)

    # 4 Resultados
    res, g = cont["resultados"], L.RESULTADOS
    # elementos em ordem de leitura; geometria de cada um em layout.RESULTADOS[id]
    for el in res["elementos"]:
        eid, tipo = el["id"], el["tipo"]
        if tipo == "subtitulo":
            nova_caixa(slide, molde, f"Resultados {eid}", g[eid], [_par(el["texto"], L.PT["subtitulo"], negrito=True)], "b")
            anota("4 Resultados", f"— {el['texto']}")
        elif tipo == "destaque":
            v, det = r(el["valor"]), [r(d) for d in el["detalhes"]]
            x, y, w, h = g[eid]
            wv = L.DESTAQUE_LARGURA
            nova_caixa(slide, molde, "Resultado destaque número", (x, y, wv, h),
                       [_par(v, L.PT["destaque"], "accent2", negrito=True)], "ctr")
            nova_caixa(slide, molde, "Resultado destaque legenda", (x + wv + 0.1, y, w - wv - 0.1, h),
                       [_par(el["rotulo"], L.PT["destaque_rotulo"], depois=4, negrito=True)]
                       + [_par(d, L.PT["destaque_detalhe"], "dk2") for d in det], "ctr")
            anota("4 Resultados", f"{v} {el['rotulo']} ({'; '.join(det)})")
        elif tipo == "grafico":
            fig = figs[el["figura"]]
            series = dados.series(fig)
            graficos.desenhar(slide, el["figura"], fig, series, g[eid], L.GRAFICO_GAP[el["figura"]])
            anota("4 Resultados", f"Gráfico {el['figura']}: " + "; ".join(
                f"{c['rotulo']} {v}" for c, v in zip(fig["categorias"], series[0]["textos"])))
        elif tipo in ("nota", "texto"):
            textos = [r(s) for s in el["paragrafos"]]
            sz = L.PT["nota"] if tipo == "nota" else L.PT[el.get("tamanho", "corpo")]
            pars = _pars(textos, sz, clr="dk2" if tipo == "nota" else "tx1")
            if el.get("caixa_template"):  # reaproveita a caixa original de Resultados
                posicionar(caixa["resultados"], *g[eid])
                escrever(caixa["resultados"], pars)
            else:
                nova_caixa(slide, molde, f"Resultados {eid}", g[eid], pars)
            anota("4 Resultados", *textos)
        else:
            raise ValueError(f"resultados: tipo desconhecido {tipo!r} em {eid}")

    # 5 Retrato da afecção
    ret = cont["retrato"]
    for i, (kpi, geo) in enumerate(zip(ret["kpis"], L.RETRATO["kpi"])):
        v = r(kpi["valor"])
        nova_caixa(slide, molde, f"Retrato KPI {i + 1}", geo, [
            _par(v, L.PT["kpi"], "accent2" if kpi.get("destaque") else "tx1", negrito=True),
            _par(kpi["rotulo"], L.PT["kpi_rotulo"], "dk2")])
        anota("5 Retrato da afecção", f"{v} {kpi['rotulo']}")
    val = ret["valor"]
    nova_caixa(slide, molde, "Retrato valor título", L.RETRATO["valor_titulo"],
               [_par(val["titulo"], L.PT["valor_titulo"], negrito=True)])
    anota("5 Retrato da afecção", f"— {val['titulo']}")
    for i, (it, geo) in enumerate(zip(val["itens"], L.RETRATO["valor"])):
        v, det = r(it["valor"]), r(it["detalhe"])
        nova_caixa(slide, molde, f"Retrato valor {i + 1}", geo, [
            _par(v, L.PT["valor"], negrito=True),
            _par(it["rotulo"], L.PT["valor_rotulo"], "dk2", negrito=True),
            _par(det, L.PT["valor_rotulo"], "dk2")])
        anota("5 Retrato da afecção", f"{v} {it['rotulo']} ({det})")
    series = dados.series(figs["volume"])
    graficos.desenhar(slide, "volume", figs["volume"], series, L.RETRATO["volume"], L.GRAFICO_GAP["volume"])
    anota("5 Retrato da afecção", "Gráfico — internações por ano: " + "; ".join(
        f"{c['rotulo']} " + " + ".join(s["textos"][i] for s in series) for i, c in enumerate(figs["volume"]["categorias"])))
    textos, nota = [r(s) for s in ret["paragrafos"]], r(ret["nota"])
    nova_caixa(slide, molde, "Retrato texto", L.RETRATO["texto"],
               [_par(t, L.PT["retrato"], depois=4) for t in textos] + [_par(nota, L.PT["nota"], "dk2")])
    remover(caixa["retrato"])
    anota("5 Retrato da afecção", *textos, nota)

    # 6-7
    textos = [r(s) for s in cont["discussao"]]
    pars = _pars(textos, L.PT["discussao"])
    for p in pars[:-1]:
        p["depois"] = 6
    escrever(caixa["discussao"], pars)
    anota("6 Discussão e limitações", *textos)
    t = r(cont["conclusao"])
    escrever(caixa["conclusao"], [_par(t, L.PT["corpo"], "bg1")])
    anota("7 Conclusão", t)

    # 8 Referências (só as citadas, na ordem de citação)
    extra = cont["referencias"]["extra"]
    lista = r.lista_referencias() + (extra if isinstance(extra, list) else [extra])  # um endereço por linha
    posicionar(caixa["referencias"], **L.REFERENCIAS)
    escrever(caixa["referencias"], [_par(s, L.PT["referencia"], depois=1) for s in lista])
    links = cont["referencias"].get("links", {})
    if links and ligar(slide, caixa["referencias"], links) != len(links):
        raise ValueError("referencias.links: endereço sem trecho correspondente no pôster")
    anota("8 Referências", *lista)

    saida.parent.mkdir(parents=True, exist_ok=True)
    prs.save(saida)
    return {"texto": registro, "fatos": {k: fatos[k] for k in sorted(r.fatos_usados)},
            "fatos_sem_uso": sorted(set(fatos) - r.fatos_usados), "citadas": r.ordem,
            "nao_citadas": sorted(set(refs) - set(r.ordem))}


def pdf(pptx: Path) -> Path | None:
    exe = next((s for s in SOFFICE if s and Path(s).exists()), None)
    if not exe:
        print("  LibreOffice não encontrado: PDF não gerado")
        return None
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(pptx.parent), str(pptx)],
                   check=True, capture_output=True, timeout=300)
    return pptx.with_suffix(".pdf")


def construir(saida_dir: Path | None = None, gerar_pdf: bool = True) -> dict:
    if not C.POSTER_TEMPLATE.exists():
        print(f"  template ausente ({C.POSTER_TEMPLATE.name}): pôster não gerado")
        return {}
    d = Path(saida_dir or C.POSTER_OUT)
    pptx = d / f"{NOME}.pptx"
    reg = montar(pptx)
    md = ["# Pôster A0 — texto final", "", "Gerado por `src/poster/build.py`; não editar à mão "
          "(editar `poster/conteudo.json`).", ""]
    for secao, linhas in reg["texto"].items():
        md += [f"## {secao}", "", *[f"- {s}" for s in linhas], ""]
    (d / "poster_texto.md").write_text("\n".join(md), encoding="utf-8")
    (d / "poster_fatos.json").write_text(json.dumps({k: reg[k] for k in ("fatos", "fatos_sem_uso", "citadas", "nao_citadas")},
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
    out = {"pptx": pptx, "pdf": pdf(pptx) if gerar_pdf else None}
    for k in ("fatos_sem_uso", "nao_citadas"):
        if reg[k]:
            print(f"  aviso — {k}: {', '.join(reg[k])}")
    return out


if __name__ == "__main__":
    print(construir(gerar_pdf="--sem-pdf" not in sys.argv))
