"""Tese · robustez da evolução da missão 1 à missão 4 (Capítulo 9).

Responde a duas perguntas sobre o modelo do script 01:
1. os alunos de um mesmo professor não são independentes. O que acontece com o intervalo quando o
   agrupamento por professor entra na conta?
2. o modelo usa só quem fez as quatro missões. O que acontece com todos os boletins válidos?

Mesmos dados e mesma preparação do script 01. Para o ponto 1, a diferença M4 - M1 de cada trajetória
é regredida na microcredencial (e na etapa, no PAA), com erros-padrão agrupados por professor.
Para o ponto 2, o modelo misto do script 01 é ajustado sobre todas as trajetórias.

Uso: python analises/06_robustez_evolucao.py
Grava resultados/robustez_evolucao_<corte>.json (só agregados).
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


R = {"corte": corte.DATA}
for g in ("BRAx", "Chip"):
    for p, fixos, suf in (("PAF", ["micro"], ""), ("PAA", ["micro", "etapa"], "_n")):
        Xf = F[(F.prog == g) & (F.protocolo == p)]
        Xt = L[(L.prog == g) & (L.protocolo == p)]
        for d in D4:
            c = d + suf
            R[f"{g}|{p}|{d}"] = {"tese": misto(Xf, c, fixos), "por_professor": por_professor(Xf, c, fixos),
                                  "todos_os_boletins": misto(Xt, c, fixos)}

(corte.RESULTADOS / f"robustez_evolucao_{corte.SUFIXO}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in R.items():
    if k == "corte":
        continue
    a, b, c = v["tese"], v["por_professor"], v["todos_os_boletins"]
    print(f"{k:28s} tese {a['dif']:7.3f} {a['ic']} n={a['trajetorias']} | professor {b['dif']:7.3f} {b['ic']} "
          f"({b['professores']} prof, {b['professores_com_alta']}% sobem, média/prof {b['media_por_professor']}) | todos {c['dif']:7.3f} {c['ic']} n={c['trajetorias']}")
