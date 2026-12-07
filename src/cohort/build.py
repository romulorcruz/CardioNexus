"""Camada 1 — Coorte (METODO §2–§3). Lê data/raw e grava tabelas linha a linha em data/processed.

Saídas (local, fora do Git):
  paciente.parquet          1 linha por paciente do universo U
  aih.parquet               1 linha por AIH isquêmica (I20–I25) dos pacientes de U
  pos_alta_<cenario>.parquet  subcoorte pós-alta (1ª AIH aguda, alta viva) com exposição e desfechos
  pos_icp_<cenario>.parquet   subcoorte pós-angioplastia
"""
from __future__ import annotations

import duckdb

from src import config as C


def _faixa_sql(col: str) -> str:
    casos = " ".join(f"when {col} between {a} and {b} then '{r}'" for a, b, r in C.FAIXAS)
    return f"case {casos} else null end"


def _map_sql(col: str, mapa: dict) -> str:
    casos = " ".join(f"when {col} = '{k}' then '{v}'" for k, v in mapa.items())
    return f"case {casos} else null end"


def construir(con: duckdb.DuckDBPyConnection | None = None) -> dict:
    C.PROC.mkdir(parents=True, exist_ok=True)
    con = con or duckdb.connect()
    raw = C.RAW.as_posix()
    ev = f"read_parquet('{raw}/eventos_202*.parquet', union_by_name=true)"
    atorva_in = ",".join(f"'{p}'" for p in C.ATORVA)
    angio_in = ",".join(f"'{p}'" for p in C.ANGIO)
    dose_case = " ".join(f"when proc_id = '{p}' then {d}" for p, d in C.ATORVA.items())

    # Universo U
    con.execute(f"""
        create or replace temp table u as
        select patient_id, sexo, ano_nascimento, idade_indice, raca_cor, uf_residencia, municipio_residencia_nome,
               teve_e10_e14, teve_i10_i15, teve_i30_i52, teve_i60_i69, teve_i70_i79
        from read_parquet('{raw}/pacientes.parquet')
        where teve_i20_i25 and criterio_mesmo_grupo and idade_indice >= 18
    """)

    # Eventos relevantes (SIH e APAC de medicamentos) dos pacientes de U
    con.execute(f"""
        create or replace temp table e as
        select patient_id, atendimento_id, base, grupo_cardiometabolico, dt_atend, dt_saida_inter, proc_id,
               sp_procrea, cidpri, morte, qt_diarias, qt_diarias_uti, val_tot_internacao,
               nm_estado_instituicao, nm_regiao_instituicao, nm_municipio_instituicao
        from {ev}
        where base in ('sih_sp', 'sia_am') and patient_id in (select patient_id from u)
    """)

    # Polifarmácia especializada: medicamentos distintos na APAC (2022–2025)
    con.execute("""
        create or replace temp table polif as
        select patient_id, count(distinct proc_id) n_med_ceaf from e where base = 'sia_am' group by 1
    """)

    # AIH isquêmicas (uma linha por atendimento_id)
    con.execute(f"""
        create or replace temp table aih0 as
        select patient_id, atendimento_id,
               min(dt_atend) adm, max(dt_saida_inter) alta,
               any_value(cidpri) cid, bool_or(morte like 'Com%') obito,
               max(qt_diarias) diarias, max(qt_diarias_uti) uti_dias, max(val_tot_internacao) valor,
               any_value(sp_procrea) sp_procrea,
               any_value(nm_estado_instituicao) estado_hosp, any_value(nm_regiao_instituicao) regiao_hosp,
               any_value(nm_municipio_instituicao) mun_hosp
        from e
        where base = 'sih_sp' and grupo_cardiometabolico = 'I20-I25'
        group by 1, 2
    """)
    estado_case = _map_sql("strip_accents(lower(trim(a.estado_hosp)))", C.ESTADO_SIGLA)
    regiao_res = _map_sql("u.uf_residencia", C.UF_REGIAO)
    con.execute(f"""
        create or replace table aih as
        select a.patient_id, a.atendimento_id, a.adm, a.alta, year(a.adm) ano, a.cid,
               case when substr(a.cid, 1, 3) = 'I25' then 'I25' else 'I20–I24' end subtipo,
               a.obito, a.diarias, a.uti_dias, (a.uti_dias > 0) uti, a.valor, a.sp_procrea,
               (a.sp_procrea in ({angio_in})) angio,
               case when a.sp_procrea = '{C.ICP_PRIMARIA}' then 'Primária' when a.sp_procrea in ({angio_in}) then 'Eletiva/outras' end tipo_icp,
               case when u.sexo = 'FEMININO' then 'Feminino' when u.sexo = 'MASCULINO' then 'Masculino' end sexo,
               (year(a.adm) - u.ano_nascimento) idade_aih,
               {_faixa_sql('(year(a.adm) - u.ano_nascimento)')} faixa_aih,
               u.uf_residencia uf_res, {regiao_res} regiao_res,
               {estado_case} uf_hosp, a.regiao_hosp,
               ({estado_case}) <> u.uf_residencia interestadual,
               (strip_accents(upper(trim(a.mun_hosp))) <> strip_accents(upper(trim(u.municipio_residencia_nome)))
                 or ({estado_case}) <> u.uf_residencia) intermunicipal,
               row_number() over (partition by a.patient_id order by a.adm, a.atendimento_id) ordem
        from aih0 a join u using (patient_id)
    """)

    # Paciente
    raca = ("case when u.raca_cor in ('N/A', '') or u.raca_cor is null then 'Sem informação' "
            "when u.raca_cor = 'INDIGENA' then 'Indígena' "
            "else upper(substr(u.raca_cor, 1, 1)) || lower(substr(u.raca_cor, 2)) end")
    con.execute(f"""
        create or replace table paciente as
        select u.patient_id,
               case when u.sexo = 'FEMININO' then 'Feminino' when u.sexo = 'MASCULINO' then 'Masculino' end sexo,
               u.idade_indice, {_faixa_sql('u.idade_indice')} faixa_etaria, {raca} raca_cor,
               u.uf_residencia uf_res, {regiao_res} regiao_res,
               u.teve_e10_e14 diabetes, u.teve_i10_i15 hipertensao, u.teve_i30_i52 outras_cardiacas,
               u.teve_i60_i69 cerebrovascular, u.teve_i70_i79 arterial,
               coalesce(p.n_med_ceaf, 0) n_med_ceaf,
               u.patient_id in (select patient_id from aih) tem_aih_isq
        from u left join polif p using (patient_id)
    """)

    # APAC de clopidogrel/atorvastatina por mês de competência
    con.execute(f"""
        create or replace temp table apac as
        select patient_id, year(dt_atend) * 12 + month(dt_atend) mes, proc_id,
               case when proc_id = '{C.CLOPIDOGREL}' then 'clop' else 'atorva' end farmaco,
               case {dose_case} else null end dose
        from e where base = 'sia_am' and proc_id in ('{C.CLOPIDOGREL}', {atorva_in})
    """)

    caminhos = {}
    for nome in ("paciente", "aih"):
        p = C.PROC / f"{nome}.parquet"
        con.execute(f"copy {nome} to '{p.as_posix()}' (format parquet)")
        caminhos[nome] = p

    for cen, par in C.CENARIOS.items():
        alta_max, fim = par["alta_max"], par["fim_seg"]
        fim_mes = f"(year(date '{fim}') * 12 + month(date '{fim}'))"
        # Índice agudo: 1ª AIH aguda (I20–I24) do paciente, alta viva, alta <= alta_max
        con.execute(f"""
            create or replace temp table idx as
            select * from (
                select a.*, row_number() over (partition by patient_id order by adm, atendimento_id) r
                from aih a where subtipo = 'I20–I24'
            ) where r = 1 and not obito and alta <= date '{alta_max}'
        """)
        con.execute(f"""
            create or replace temp table pa as
            select i.patient_id, i.atendimento_id idx_aih, i.adm, i.alta, i.angio,
                   year(i.adm) * 12 + month(i.adm) m_adm, year(i.alta) * 12 + month(i.alta) m_alta,
                   p.sexo, p.faixa_etaria, p.raca_cor, p.regiao_res, p.uf_res
            from idx i join paciente p using (patient_id)
        """)
        con.execute(f"""
            create or replace temp table expo as
            select pa.patient_id,
                   coalesce(bool_or(ap.farmaco = 'clop' and ap.mes < pa.m_adm), false) clop_prior,
                   coalesce(bool_or(ap.farmaco = 'atorva' and ap.mes < pa.m_adm), false) atorva_prior,
                   coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between pa.m_alta and pa.m_alta + {C.JANELA_MESES}), false) clop_win,
                   coalesce(bool_or(ap.farmaco = 'atorva' and ap.mes between pa.m_alta and pa.m_alta + {C.JANELA_MESES}), false) atorva_win,
                   max(case when ap.farmaco = 'atorva' and ap.mes between pa.m_alta and pa.m_alta + {C.JANELA_MESES} then ap.dose end) dose_max_win
            from pa left join apac ap using (patient_id) group by 1
        """)
        # Desfechos: reinternação isquêmica AGUDA após a janela, até o fim do seguimento
        con.execute(f"""
            create or replace temp table desf as
            select pa.patient_id,
                   coalesce(bool_or(a.subtipo = 'I20–I24' and year(a.adm) * 12 + month(a.adm) between pa.m_alta and pa.m_alta + {C.JANELA_MESES}
                                    and a.adm > pa.alta), false) evento_janela,
                   min(case when a.subtipo = 'I20–I24' and year(a.adm) * 12 + month(a.adm) > pa.m_alta + {C.JANELA_MESES}
                             and a.adm <= date '{fim}' then year(a.adm) * 12 + month(a.adm) end) m_reint
            from pa left join aih a on a.patient_id = pa.patient_id and a.atendimento_id <> pa.idx_aih
            group by 1
        """)
        con.execute(f"""
            create or replace temp table pos_alta as
            select pa.*, x.clop_prior, x.atorva_prior, x.clop_win, x.atorva_win,
                   case when x.dose_max_win <= 20 then '10–20 mg' when x.dose_max_win = 40 then '40 mg'
                        when x.dose_max_win = 80 then '80 mg' end faixa_dose,
                   d.evento_janela, (d.m_reint is not null) evento,
                   greatest(coalesce(d.m_reint, {fim_mes}) - (pa.m_alta + {C.JANELA_MESES}), 0) pessoa_meses
            from pa join expo x using (patient_id) join desf d using (patient_id)
        """)
        p = C.PROC / f"pos_alta_{cen}.parquet"
        con.execute(f"copy pos_alta to '{p.as_posix()}' (format parquet)")
        caminhos[f"pos_alta_{cen}"] = p

        # Subcoorte pós-ICP: 1ª AIH isquêmica com angioplastia, alta viva, alta <= alta_max
        con.execute(f"""
            create or replace temp table icp as
            select * from (
                select a.*, row_number() over (partition by patient_id order by adm, atendimento_id) r
                from aih a where angio
            ) where r = 1 and not obito and alta <= date '{alta_max}'
        """)
        con.execute("""
            create or replace temp table polif_icp_pre as
            select i.patient_id, count(distinct e.proc_id) n_med_ceaf_pre
            from icp i
            left join e on e.patient_id = i.patient_id
                       and e.base = 'sia_am'
                       and year(e.dt_atend) * 12 + month(e.dt_atend) < year(i.adm) * 12 + month(i.adm)
            group by 1
        """)
        con.execute(f"""
            create or replace temp table pos_icp as
            select i.patient_id, i.alta, i.tipo_icp, i.intermunicipal, p.sexo, p.faixa_etaria, p.raca_cor, p.regiao_res,
                   coalesce(pp.n_med_ceaf_pre, 0) n_med_ceaf_pre,
                   coalesce(bool_or(ap.farmaco = 'clop' and ap.mes < year(i.adm) * 12 + month(i.adm)), false) clop_prior,
                   coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta)
                                    and year(i.alta) * 12 + month(i.alta) + {C.JANELA_MESES}), false) clop_win,
                   (coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta)
                                     and year(i.alta) * 12 + month(i.alta) + {C.JANELA_MESES}), false)
                    and coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta) + 4
                                         and year(i.alta) * 12 + month(i.alta) + 6), false)) clop_6m,
                   (coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta)
                                     and year(i.alta) * 12 + month(i.alta) + {C.JANELA_MESES}), false)
                    and coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta) + 4
                                         and year(i.alta) * 12 + month(i.alta) + 6), false)
                    and coalesce(bool_or(ap.farmaco = 'clop' and ap.mes between year(i.alta) * 12 + month(i.alta) + 10
                                         and year(i.alta) * 12 + month(i.alta) + 12), false)) clop_12m
            from icp i join paciente p using (patient_id)
            left join polif_icp_pre pp using (patient_id)
            left join apac ap on ap.patient_id = i.patient_id
            group by 1, 2, 3, 4, 5, 6, 7, 8, 9
        """)
        p = C.PROC / f"pos_icp_{cen}.parquet"
        con.execute(f"copy pos_icp to '{p.as_posix()}' (format parquet)")
        caminhos[f"pos_icp_{cen}"] = p

    return caminhos


if __name__ == "__main__":
    for k, v in construir().items():
        print(k, "->", v)
