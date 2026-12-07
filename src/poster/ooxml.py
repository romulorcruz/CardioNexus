"""Edição do slide do template sem recriar nada: troca o texto das caixas existentes e acrescenta
caixas copiadas de uma caixa do próprio template (mesma fonte, cor e margens).

Os trechos usam cores do tema (`schemeClr`): tx1, bg1, bg2, dk2, accent2...
"""
from __future__ import annotations

import copy

from lxml import etree
from pptx.oxml.ns import qn
from pptx.util import Inches


def _ids(arvore) -> int:
    return max(int(e.get("id")) for e in arvore.iter(qn("p:cNvPr"))) + 1


def escrever(el, paragrafos: list[dict], ancora: str | None = None) -> None:
    """paragrafos: [{"trechos": [(texto, {sz, b, clr, spc})], "depois": pt}].
    Reaproveita o primeiro <a:pPr> e o <a:rPr> do template; só muda tamanho, negrito e cor."""
    txb = el.find(qn("p:txBody"))
    if ancora:
        txb.find(qn("a:bodyPr")).set("anchor", ancora)
    ps = txb.findall(qn("a:p"))
    p_molde = ps[-1]
    rpr_molde = next(r for p in ps for r in p.iter(qn("a:rPr")))
    for p in ps:
        txb.remove(p)
    for par in paragrafos:
        p = etree.SubElement(txb, qn("a:p"))
        ppr = copy.deepcopy(p_molde.find(qn("a:pPr")))
        for filho in list(ppr):
            ppr.remove(filho)
        if par.get("depois"):
            sa = etree.SubElement(ppr, qn("a:spcAft"))
            etree.SubElement(sa, qn("a:spcPts")).set("val", str(int(par["depois"] * 100)))
        etree.SubElement(ppr, qn("a:buNone"))
        p.append(ppr)
        ultimo = None
        for texto, o in par["trechos"]:
            r = etree.SubElement(p, qn("a:r"))
            rpr = copy.deepcopy(rpr_molde)
            rpr.set("lang", "pt-BR")
            rpr.set("sz", str(int(o["sz"] * 100)))
            rpr.set("b", "1" if o.get("b") else "0")
            rpr.attrib.pop("spc", None)
            if o.get("spc"):
                rpr.set("spc", str(o["spc"]))
            fill = rpr.find(qn("a:solidFill"))
            for c in list(fill):
                fill.remove(c)
            etree.SubElement(fill, qn("a:schemeClr")).set("val", o.get("clr", "tx1"))
            r.append(rpr)
            etree.SubElement(r, qn("a:t")).text = texto
            ultimo = rpr
        fim = etree.SubElement(p, qn("a:endParaRPr"))
        fim.set("lang", "pt-BR")
        fim.set("sz", ultimo.get("sz"))


def posicionar(el, x=None, y=None, w=None, h=None) -> None:
    """Polegadas; None mantém o valor do template."""
    xfrm = el.find(qn("p:spPr")).find(qn("a:xfrm"))
    off, ext = xfrm.find(qn("a:off")), xfrm.find(qn("a:ext"))
    for no, att, v in ((off, "x", x), (off, "y", y), (ext, "cx", w), (ext, "cy", h)):
        if v is not None:
            no.set(att, str(int(Inches(v))))


def nova_caixa(slide, molde, nome: str, geo: tuple, paragrafos: list[dict], ancora: str = "t"):
    """Copia a caixa `molde` do template, dá novo id/nome e posição `geo` = (x, y, w, h)."""
    arvore = slide.shapes._spTree
    el = copy.deepcopy(molde)
    c = el.find(qn("p:nvSpPr")).find(qn("p:cNvPr"))
    c.set("id", str(_ids(arvore)))
    c.set("name", nome)
    arvore.append(el)
    posicionar(el, *geo)
    escrever(el, paragrafos, ancora)
    return el


def remover(el) -> None:
    el.getparent().remove(el)
