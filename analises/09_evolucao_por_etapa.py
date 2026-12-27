"""Tese · evolução da missão 1 à missão 4 no PAA, separada por etapa de ensino (Capítulo 9).

A Tabela do PAA reúne as etapas (etapa como fator do modelo). Aqui a mesma conta é feita dentro de cada
etapa, com o mesmo modelo multinível do script 01 e com erros-padrão agrupados por professor (script 06).
Inclui a média das quatro dimensões e o teste de diferença entre etapas.

Uso: python analises/09_evolucao_por_etapa.py
Grava resultados/evolucao_por_etapa_<corte>.json (só agregados).
"""
import csv
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corte

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
D4 = ["exploracao", "experimentacao", "reflexao", "colaboracao"]
ESCALA = {"PAF": (2, 5), "EM": (2, 5), "F2": (1, 4), "F1": (1, 3)}
PROG = {"MannaBRAx 2": "BRAx", "Manna Champion CHIP": "Chip"}

bol = pd.read_csv(corte.TSV / "bol.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False).replace("NULL", "")
for c in D4 + ["numero", "suspeito"]:
    bol[c] = pd.to_numeric(bol[c], errors="coerce")
bol["prog"] = bol.prog.map(PROG)


def micro_curta(m):
    for chave, nome in (("IoD", "IoD"), ("P4C", "P4C"), ("Eletrônica Digital II", "ED2"), ("Inteligência Artificial", "IA"),
                        ("Inovação", "Inovação"), ("Microeletrônica", "Microeletrônica"), ("Fabricação", "Fabricação"), ("IoT", "IoT")):
        if chave in m:
            return nome
    return m


bol["micro"] = bol.mc.map(micro_curta)
bol["etapa"] = bol.modalidade
bol["protocolo"] = np.where(bol.modalidade == "PAF", "PAF", "PAA")
for d in D4:
    lo = bol.etapa.map(lambda e: ESCALA[e][0]); hi = bol.etapa.map(lambda e: ESCALA[e][1])
    bol[f"{d}_n"] = ((bol[d] - lo) / (hi - lo) * 100).clip(0, 100)
L = bol[(bol.suspeito == 0) & bol.numero.between(1, 4)].copy()
L["traj"] = L.alunoId + "|" + L.bootcampId
nm = bol[bol.suspeito == 0].assign(traj=lambda x: x.alunoId + "|" + x.bootcampId).groupby("traj").numero.nunique()
F = L[L.traj.isin(nm[nm >= 4].index)]


def formula(base, X, fixos):
    return base + "".join(f" + C({v})" for v in fixos if X[v].nunique() > 1)


def misto(X, c, fixos):
    X = X.dropna(subset=[c])
    m = smf.mixedlm(formula(f"{c} ~ C(numero)", X, fixos), X, groups=X["traj"]).fit(reml=True)
    lo, hi = m.conf_int().loc["C(numero)[T.4]"]
    return {"dif": round(float(m.params["C(numero)[T.4]"]), 3), "ic": [round(float(lo), 3), round(float(hi), 3)],
            "trajetorias": int(X.traj.nunique())}


def por_professor(X, c, fixos):
    w = X.pivot_table(index="traj", columns="numero", values=c)
    info = X.drop_duplicates("traj").set_index("traj")[["professorId", "bootcampId"] + fixos]
    D = info.join((w[4] - w[1]).rename("dif")).dropna(subset=["dif"])
    # efeito médio nas mesmas proporções da amostra: fatores centrados
    termos = [v for v in fixos if D[v].nunique() > 1]
    f = "dif ~ 1" + "".join(f" + C({v})" for v in termos)
    ols = smf.ols(f, D).fit()
    dm = ols.model.exog.mean(axis=0)
    rob = ols.get_robustcov_results(cov_type="cluster", groups=pd.factorize(D.professorId)[0], use_correction=True)
    t = rob.t_test(dm)
    lo, hi = np.ravel(t.conf_int())
    medias = D.groupby("professorId").dif.mean()
    return {"dif": round(float(np.ravel(t.effect)[0]), 3), "ic": [round(float(lo), 3), round(float(hi), 3)],
            "professores": int(D.professorId.nunique()), "aplicacoes": int(D.bootcampId.nunique()),
            "media_por_professor": round(float(medias.mean()), 3),
            "professores_com_alta": round(100 * float((medias > 0).mean()), 1)}


L["media4_n"] = L[[f"{d}_n" for d in D4]].mean(axis=1)
F = L[L.traj.isin(nm[nm >= 4].index)]
R = {"corte": corte.DATA}
for g in ("BRAx", "Chip"):
    for e in ("EM", "F2", "F1"):
        X = F[(F.prog == g) & (F.etapa == e)]
        if X.traj.nunique() < 30:
            continue
        for d in D4 + ["media4"]:
            c = f"{d}_n"
            w = X.pivot_table(index="traj", columns="numero", values=c)
            R[f"{g}|{e}|{d}"] = {"m1": round(float(w[1].mean()), 1), "m4": round(float(w[4].mean()), 1),
                                 "multinivel": misto(X, c, ["micro"]), "por_professor": por_professor(X, c, ["micro"])}
    # a mudança difere entre as etapas? diferença M4 - M1 por trajetória, erros agrupados por professor
    X = F[(F.prog == g) & (F.protocolo == "PAA")]
    if g == "Chip":
        X = X[X.etapa != "F1"]
    for d in D4 + ["media4"]:
        w = X.pivot_table(index="traj", columns="numero", values=f"{d}_n")
        D = X.drop_duplicates("traj").set_index("traj")[["professorId", "micro", "etapa"]].join((w[4] - w[1]).rename("dif")).dropna()
        m = smf.ols("dif ~ C(micro) + C(etapa)", D).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(D.professorId)[0]}, use_t=True)
        t = m.wald_test_terms(skip_single=False, scalar=True).table.loc["C(etapa)"]
        R[f"{g}|entre_etapas|{d}"] = {"p": round(float(t["pvalue"]), 4)}

(corte.RESULTADOS / f"evolucao_por_etapa_{corte.SUFIXO}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in R.items():
    if k == "corte":
        continue
    if "p" in v:
        print(f"{k:32s} p = {v['p']}"); continue
    a, b = v["multinivel"], v["por_professor"]
    print(f"{k:24s} {v['m1']:5.1f} -> {v['m4']:5.1f} | multinível {a['dif']:6.2f} {a['ic']} n={a['trajetorias']} | professor {b['ic']} "
          f"({b['professores']} prof, {b['professores_com_alta']}% sobem)")
