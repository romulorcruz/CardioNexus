"""Verificações de qualidade (METODO §8). Grava outputs/qa_relatorio.md (local, fora do Git)."""
from __future__ import annotations

import duckdb
import pandas as pd

from src import config as C


def relatorio(resultado: dict) -> bool:
    con = duckdb.connect()
    P = C.PROC.as_posix()
    checks = []

    def ok(nome, cond, det=""):
        checks.append((nome, bool(cond), det))

    dup = con.execute(f"select count(*) - count(distinct atendimento_id) from '{P}/aih.parquet'").fetchone()[0]
    ok("AIH deduplicada (1 linha por atendimento_id)", dup == 0)
    menores = con.execute(f"select count(*) from '{P}/aih.parquet' where idade_aih < 18").fetchone()[0]
    ok("Sem AIH de menores de 18 anos", menores == 0)
    t = resultado["tabelas"]
    k = t["K_kpis.csv"].set_index("metrica")
    vol = t["D1_volume_ano.csv"]
    ok("Volume por ano×subtipo reconcilia com o total de AIH", abs(vol["estimativa"].sum() - k.loc["n_aih", "estimativa"]) < 1,
       "(antes de supressão; compara apenas se nenhuma célula suprimida)")
    for nome, df in t.items():
        e = []
        if (df["numerador"].dropna() < C.N_MIN).any() or (df["denominador"].dropna() < C.N_MIN).any():
            e.append("contagem < 10 publicada")
        if df.loc[df["suprimido"], "estimativa"].notna().any():
            e.append("estimativa em célula suprimida")
        ok(f"Supressão íntegra: {nome}", not e, "; ".join(e))
    ok("Sem erros reportados pela camada de supressão", not resultado["erros"], str(resultado["erros"]))
    sens = t["H8_icp.csv"]
    ok("Cenário de sensibilidade de datas executado", (sens["metrica"] == "sem_clop_sens").any())
    ok("Ponte ICP presente em K_kpis.csv", "prop_icp" in k.index and "valor_mediano_icp" in k.index)
    ok("H8_persistencia.csv gerada e não vazia", "H8_persistencia.csv" in t and len(t["H8_persistencia.csv"]) > 0)
    ok("H8_deslocamento.csv gerada e não vazia", "H8_deslocamento.csv" in t and len(t["H8_deslocamento.csv"]) > 0)

    linhas = ["# Relatório de QA (local)", "", "| Verificação | Resultado | Detalhe |", "|---|---|---|"]
    linhas += [f"| {n} | {'OK' if c else 'FALHA'} | {d} |" for n, c, d in checks]
    C.OUT.mkdir(parents=True, exist_ok=True)
    (C.OUT / "qa_relatorio.md").write_text("\n".join(linhas), encoding="utf-8")
    return all(c for _, c, _ in checks)
