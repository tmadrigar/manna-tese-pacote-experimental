"""Tese · a subida da rubrica do professor da missão 1 à missão 4 (Capítulo 9).

A tese mostra as médias da rubrica na missão 1 e na 4. Este script testa a diferença na mesma
equipe (equipes com rubrica nas duas missões), com erros-padrão agrupados por professor.
Segue a preparação do script 01: rubrica levada a 0-100 por (v-1)*25, média das quatro dimensões
de processo, equipes com boletim válido dos alunos na missão.

Uso: python analises/07_rubrica_teste.py
Grava resultados/rubrica_teste_<corte>.json (só agregados).
"""
import csv
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import t as dist_t, wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corte

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
D4 = ["exploracao", "experimentacao", "reflexao", "colaboracao"]
PROG = {"MannaBRAx 2": "BRAx", "Manna Champion CHIP": "Chip"}


def ler(nome):
    df = pd.read_csv(corte.TSV / f"{nome}.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    return df.replace("NULL", "")


bol, rub, eq = ler("bol"), ler("rub"), ler("eq")
for df, cols in ((bol, ["numero", "suspeito"]), (rub, D4 + ["numero"])):
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
bol["prog"] = bol.prog.map(PROG)
bol["protocolo"] = np.where(bol.modalidade == "PAF", "PAF", "PAA")
rub["prof"] = rub[D4].sub(1).mul(25).mean(axis=1)

equipes = eq.merge(bol[bol.suspeito == 0][["alunoId", "bootcampId", "numero", "prog", "protocolo"]], on=["alunoId", "bootcampId"])
equipes = equipes[["equipeId", "bootcampId", "numero", "prog", "protocolo"]].drop_duplicates()
P = rub.merge(equipes, on=["equipeId", "bootcampId", "numero"])
duplicadas = int(P.duplicated(["equipeId", "numero"]).sum())


def agrupado(D, col):
    """média da diferença com erro-padrão agrupado por professor"""
    m = smf.ols(f"{col} ~ 1", D).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(D.professorId)[0]}, use_t=True)
    lo, hi = m.conf_int().loc["Intercept"]
    return {"dif": round(float(m.params["Intercept"]), 2), "ic": [round(float(lo), 2), round(float(hi), 2)], "p": float(m.pvalues["Intercept"])}


R = {"corte": corte.DATA, "linhas_repetidas_equipe_missao": duplicadas, "grupos": {}}
for g in ("BRAx", "Chip"):
    for p in ("PAF", "PAA"):
        X = P[(P.prog == g) & (P.protocolo == p)]
        r = {}
        for nome, col in [("media", "prof")] + [(d, d) for d in D4]:
            w = X.pivot_table(index="equipeId", columns="numero", values=col)[[1, 4]].dropna()
            fator = 1 if col == "prof" else 25  # dimensões na escala 1-5 levadas a 0-100
            D = ((w[4] - w[1]) * fator).rename("dif").to_frame()
            D["professorId"] = X.drop_duplicates("equipeId").set_index("equipeId").professorId
            res = agrupado(D, "dif")
            res.update({"equipes": int(len(D)), "professores": int(D.professorId.nunique()),
                        "m1": round(float(w[1].mean() if col == "prof" else (w[1].mean() - 1) * 25), 1),
                        "m4": round(float(w[4].mean() if col == "prof" else (w[4].mean() - 1) * 25), 1),
                        "sobem_pct": round(100 * float((D.dif > 0).mean()), 1),
                        "iguais_pct": round(100 * float((D.dif == 0).mean()), 1),
                        "descem_pct": round(100 * float((D.dif < 0).mean()), 1),
                        "wilcoxon_p": float(wilcoxon(D.dif[D.dif != 0]).pvalue)})
            if col == "prof":
                por = D.groupby("professorId").dif.mean()
                e = dist_t.ppf(.975, len(por) - 1) * por.std(ddof=1) / math.sqrt(len(por))
                res["peso_igual_por_professor"] = {"dif": round(float(por.mean()), 2), "ic": [round(float(por.mean() - e), 2), round(float(por.mean() + e), 2)]}
                res["m1_no_teto_pct"] = round(100 * float((w[1] >= 100).mean()), 1)
            r[nome] = res
        R["grupos"][f"{g}|{p}"] = r

# valores da tabela "Professor e aluno": só as equipes com rubrica e boletim nas missões 1 e 4
ESC = {"PAF": (2, 5), "EM": (2, 5), "F2": (1, 4), "F1": (1, 3)}
L = bol[bol.suspeito == 0].copy()
for d in D4:
    L[d] = pd.to_numeric(L[d], errors="coerce")
    lo = L.modalidade.map(lambda e: ESC[e][0]); hi = L.modalidade.map(lambda e: ESC[e][1])
    L[f"{d}_a"] = np.where(L.protocolo == "PAF", (L[d] - 1) * 25, ((L[d] - lo) / (hi - lo) * 100).clip(0, 100))
times = eq.merge(L[["alunoId", "bootcampId", "numero", "prog", "protocolo"] + [f"{d}_a" for d in D4]], on=["alunoId", "bootcampId"])
times = times.groupby(["equipeId", "bootcampId", "numero", "prog", "protocolo"])[[f"{d}_a" for d in D4]].mean().reset_index()
Q = rub.merge(times, on=["equipeId", "bootcampId", "numero"])
Q["alunos"] = Q[[f"{d}_a" for d in D4]].mean(axis=1)
Q["dist"] = sum((Q[f"{d}_a"] - (Q[d] - 1) * 25).abs() for d in D4) / 4
R["tabela_pareada"] = {}
for g in ("BRAx", "Chip"):
    for p in ("PAF", "PAA"):
        X = Q[(Q.prog == g) & (Q.protocolo == p)]
        n = X[X.numero.isin([1, 4])].groupby("equipeId").numero.nunique()
        M = X[X.equipeId.isin(n[n == 2].index)]
        v = M.groupby("numero")[["prof", "alunos", "dist"]].mean()
        R["tabela_pareada"][f"{g}|{p}"] = {"equipes": int(M.equipeId.nunique()),
                                           **{f"{c}_m{m}": round(float(v.loc[m, c]), 1) for c in ("prof", "alunos", "dist") for m in (1, 4)}}

(corte.RESULTADOS / f"rubrica_teste_{corte.SUFIXO}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print("linhas repetidas:", duplicadas)
for k, r in R["grupos"].items():
    m = r["media"]
    print(f"{k}: equipes={m['equipes']} prof={m['professores']} M1={m['m1']} M4={m['m4']} dif={m['dif']} IC={m['ic']} p={m['p']:.3f} "
          f"sobe/igual/desce={m['sobem_pct']}/{m['iguais_pct']}/{m['descem_pct']} teto M1={m['m1_no_teto_pct']}% peso igual={m['peso_igual_por_professor']}")
    print("    " + " | ".join(f"{d[:5]} {r[d]['dif']} {r[d]['ic']}" for d in D4))
