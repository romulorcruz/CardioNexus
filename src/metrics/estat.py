"""Estimadores (METODO §4–§5): Wilson, Poisson exato, mediana/IQR e padronização direta."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy.stats import chi2

Z = 1.959963984540054


def wilson(k: float, n: float) -> tuple[float, float, float]:
    if n <= 0:
        return (np.nan, np.nan, np.nan)
    p = k / n
    den = 1 + Z**2 / n
    centro = (p + Z**2 / (2 * n)) / den
    meia = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / den
    return (p, max(0.0, centro - meia), min(1.0, centro + meia))


def poisson_taxa(eventos: float, pessoa_tempo: float, por: float = 100.0) -> tuple[float, float, float]:
    if pessoa_tempo <= 0:
        return (np.nan, np.nan, np.nan)
    li = chi2.ppf(0.025, 2 * eventos) / 2 if eventos > 0 else 0.0
    ls = chi2.ppf(0.975, 2 * (eventos + 1)) / 2
    f = por / pessoa_tempo
    return (eventos * f, li * f, ls * f)


def linha(painel, metrica, e1, v1, e2, v2, num, den, est, li, ls, unidade, tipo, nota=""):
    return dict(painel=painel, metrica=metrica, estrato_1=e1, valor_1=v1, estrato_2=e2, valor_2=v2,
                numerador=num, denominador=den, estimativa=est, ic_inf=li, ic_sup=ls,
                unidade=unidade, tipo=tipo, nota=nota)


def proporcoes(df: pd.DataFrame, flag: str, painel: str, metrica: str, unidade: str,
               e1: str | None = None, e2: str | None = None, nota: str = "") -> list[dict]:
    """Proporção de `flag` (bool) por estratos e1 (e e2). Sem estrato = total."""
    chaves = [c for c in (e1, e2) if c]
    out = []
    grupos = df.groupby(chaves, dropna=False, observed=True) if chaves else [((), df)]
    for chave, g in grupos:
        chave = chave if isinstance(chave, tuple) else (chave,)
        k, n = int(g[flag].sum()), int(len(g))
        p, li, ls = wilson(k, n)
        v1 = chave[0] if e1 else "Total"
        v2 = chave[1] if e2 else ""
        out.append(linha(painel, metrica, e1 or "total", v1, e2 or "", v2, k, n, p, li, ls, unidade, "proporcao", nota))
    return out


def medianas(df: pd.DataFrame, col: str, painel: str, metrica: str, unidade: str,
             e1: str | None = None, nota: str = "") -> list[dict]:
    out = []
    grupos = df.groupby(e1, dropna=False, observed=True) if e1 else [("Total", df)]
    for v, g in grupos:
        x = g[col].dropna()
        out.append(linha(painel, metrica, e1 or "total", v, "", "", np.nan, int(len(x)),
                         float(x.median()) if len(x) else np.nan,
                         float(x.quantile(.25)) if len(x) else np.nan,
                         float(x.quantile(.75)) if len(x) else np.nan, unidade, "mediana", nota))
    return out


def padronizada(df: pd.DataFrame, flag: str, grupo: str, estratos: list[str]) -> pd.DataFrame:
    """Padronização direta (METODO §5). Padrão = distribuição de todo o df nos `estratos`."""
    pesos = df.groupby(estratos, observed=True).size()
    pesos = pesos / pesos.sum()
    res = []
    for g, d in df.groupby(grupo, observed=True):
        t = d.groupby(estratos, observed=True)[flag].agg(["sum", "count"])
        t = t.reindex(pesos.index)
        if t["count"].isna().any() or (t["count"] == 0).any():
            res.append(dict(grupo=g, taxa=np.nan, li=np.nan, ls=np.nan, k=int(d[flag].sum()), n=len(d), estimavel=False))
            continue
        p = t["sum"] / t["count"]
        taxa = float((pesos * p).sum())
        var = float((pesos**2 * p * (1 - p) / t["count"]).sum())
        se = math.sqrt(var)
        res.append(dict(grupo=g, taxa=taxa, li=max(0.0, taxa - Z * se), ls=min(1.0, taxa + Z * se),
                        k=int(d[flag].sum()), n=len(d), estimavel=True))
    return pd.DataFrame(res)
