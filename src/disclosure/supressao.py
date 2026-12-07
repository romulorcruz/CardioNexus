"""Camada 3 — Proteção de divulgação (METODO §6).

Primária: suprime estimativa quando denominador < N, numerador < N ou (denominador − numerador) < N
(proporções); eventos < N (taxas); n < N (medianas); contagem < N (contagens).
Complementar: em contagens, proporções e taxas, se uma partição tem exatamente uma célula suprimida
(recuperável por subtração do Total), suprime a menor restante.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import N_MIN


def _primaria(r: pd.Series) -> bool:
    num, den, tipo = r["numerador"], r["denominador"], r["tipo"]
    if tipo == "proporcao":
        return den < N_MIN or num < N_MIN or (den - num) < N_MIN
    if tipo == "taxa":
        return num < N_MIN or r.get("n_pacientes", N_MIN) < N_MIN
    if tipo == "mediana":
        return den < N_MIN
    if tipo == "contagem":
        return num < N_MIN
    return False


def _complementar(df: pd.DataFrame) -> None:
    """Se uma partição (categorias de um mesmo estrato) tem exatamente uma célula suprimida,
    ela poderia ser recuperada subtraindo as demais do Total; suprime a menor restante.
    Vale para tipos aditivos (contagem, proporção, taxa). Tabelas cruzadas são varridas nas
    duas direções até estabilizar."""
    adit = df["tipo"].isin(["contagem", "proporcao", "taxa"]) & (df["estrato_1"].astype(str).str.lower() != "total")
    chaves = [["painel", "metrica", "estrato_1", "estrato_2", "valor_2"],
              ["painel", "metrica", "estrato_1", "estrato_2", "valor_1"]]
    mudou = True
    while mudou:
        mudou = False
        for k in chaves:
            for _, idx in df[adit].groupby(k, dropna=False).groups.items():
                g = df.loc[idx]
                if len(g) > 1 and g["suprimido"].sum() == 1:
                    resto = g[~g["suprimido"]]
                    col = "numerador" if (g["tipo"] == "contagem").all() else "denominador"
                    df.loc[resto[col].idxmin(), "suprimido"] = True
                    mudou = True


def aplicar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["suprimido"] = df.apply(_primaria, axis=1)
    _complementar(df)
    s = df["suprimido"]
    for c in ["estimativa", "ic_inf", "ic_sup"]:
        df.loc[s, c] = np.nan
    # contagens publicadas só quando >= N_MIN (e nunca para células suprimidas)
    for c in ["numerador", "denominador"]:
        df[c] = df[c].astype("float")
        df.loc[s | (df[c] < N_MIN), c] = np.nan
    if "n_pacientes" in df:
        df.loc[s | (df["n_pacientes"] < N_MIN), "n_pacientes"] = np.nan
    return df


def verificar(df: pd.DataFrame) -> list[str]:
    """Varredura final: nenhuma contagem publicada < N_MIN; nenhuma estimativa em célula suprimida."""
    erros = []
    for c in ["numerador", "denominador", "n_pacientes"]:
        if c in df and (df[c].dropna() < N_MIN).any():
            erros.append(f"{c} < {N_MIN} publicado")
    if df.loc[df["suprimido"], "estimativa"].notna().any():
        erros.append("estimativa em célula suprimida")
    prop = df[(df["tipo"] == "proporcao") & ~df["suprimido"]]
    comp = prop["denominador"] - prop["numerador"]
    if (comp.dropna() < N_MIN).any():
        erros.append("complemento < N_MIN publicado")
    adit = df[df["tipo"].isin(["contagem", "proporcao", "taxa"]) & (df["estrato_1"] != "Total")]
    for k, g in adit.groupby(["painel", "metrica", "estrato_1", "estrato_2", "valor_2"], dropna=False):
        if len(g) > 1 and g["suprimido"].sum() == 1:
            erros.append(f"célula suprimida recuperável por subtração: {k[:3]}")
    return erros
