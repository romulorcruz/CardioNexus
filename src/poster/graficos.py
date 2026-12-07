"""Gráficos nativos do PowerPoint para o pôster (editáveis depois no próprio PowerPoint).

Rótulos de dado são escritos ponto a ponto com o texto já formatado em pt-BR (não dependem da
localidade de quem abre o arquivo). Eixo de valor oculto: o valor está no rótulo.
"""
from __future__ import annotations

from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_MARK
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from src.poster.layout import CORES, PT

TIPO = {
    "barras_h": XL_CHART_TYPE.BAR_CLUSTERED,
    "colunas": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "colunas_empilhadas": XL_CHART_TYPE.COLUMN_STACKED,
}


def _fonte(f, sz, bold=False, cor="navy"):
    f.name, f.size, f.bold = "Arial", Pt(sz), bold
    f.color.rgb = CORES[cor]


def desenhar(slide, nome: str, fig: dict, series: list[dict], geo: tuple, gap: int = 45):
    """fig: entrada de poster/figuras.json; series: saída de src.poster.dados.series(fig)."""
    cd = CategoryChartData()
    cd.categories = [c["rotulo"] for c in fig["categorias"]]
    for s in series:
        cd.add_series(s["nome"], s["valores"])
    x, y, w, h = (Inches(v) for v in geo)
    gf = slide.shapes.add_chart(TIPO[fig["tipo"]], x, y, w, h, cd)
    gf.name = f"Gráfico {nome}"
    ch = gf.chart
    ch.has_title = False
    _fonte(ch.font, PT["grafico"])

    empilhado = fig["tipo"] == "colunas_empilhadas"
    ch.has_legend = empilhado
    if empilhado:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        _fonte(ch.legend.font, PT["legenda"])

    va = ch.value_axis
    va.has_major_gridlines = False
    va.visible = False
    va.minimum_scale = 0
    if fig.get("vmax"):
        va.maximum_scale = fig["vmax"]
    ca = ch.category_axis
    ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.format.line.color.rgb = CORES["suave"]
    _fonte(ca.tick_labels.font, PT["legenda"] if empilhado else PT["grafico"])
    if fig["tipo"] == "barras_h":
        ca.reverse_order = True  # primeira categoria no topo

    plot = ch.plots[0]
    plot.gap_width = gap
    plot.vary_by_categories = False
    for s, ser in zip(series, plot.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = CORES[s["cor"]]
        for i, (cor, texto) in enumerate(zip(s["cores"], s["textos"])):
            pt = ser.points[i]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = CORES[cor]
            if not s["rotulos"]:
                continue
            dl = pt.data_label
            dl.position = XL_LABEL_POSITION.INSIDE_END if empilhado else XL_LABEL_POSITION.OUTSIDE_END
            dl.text_frame.text = texto
            dl.text_frame._txBody.find(qn("a:bodyPr")).set("wrap", "none")  # "2,38%" numa linha só
            _fonte(dl.text_frame.paragraphs[0].runs[0].font, PT["legenda"] if empilhado else PT["grafico"],
                   bold=True, cor="branco" if empilhado else "navy")
    return gf
