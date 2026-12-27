"""Tese · subida em cada dimensão com os envios em dias diferentes ou no mesmo dia, e ordem das microcredenciais.

1. A subida em cada dimensão, programa e protocolo, com os envios em dias diferentes ou no mesmo dia (Capítulo 9).
2. Alunos com sequência IoD > P4C e, depois, IA (Capítulo 10).
3. Início das aplicações e parcela ainda sem quarta missão, por protocolo (Capítulo 9).
A ordem cronológica usa a coluna `ordem`, porque os dados públicos não têm horário.
Uso: python analises/11_subida_por_dia.py
Grava resultados/subida_por_dia_<corte>.json.
"""
import csv
import json

import numpy as np
import pandas as pd
from scipy.stats import t as tstud

import corte

D = ["exploracao", "experimentacao", "reflexao", "colaboracao"]
E = {"PAF": (2, 5), "EM": (2, 5), "F2": (1, 4), "F1": (1, 3)}
b = pd.read_csv(corte.TSV / "bol.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False).replace("NULL", "")
b = b[b.suspeito == "0"].copy()
b["t"] = pd.to_datetime(b.createdAt); b["ordem"] = b.ordem.astype(int); b["numero"] = b.numero.astype(int)
lo, hi = b.modalidade.map(lambda x: E[x][0]), b.modalidade.map(lambda x: E[x][1])
b["m"] = (b[D].astype(float).mean(axis=1) - lo) / (hi - lo) * 100
b["k"] = b.alunoId + "|" + b.bootcampId
b["prot"] = (b.modalidade == "PAF").map({True: "PAF", False: "PAA"})
g = b[b.numero.isin([1, 2, 3, 4])].sort_values("ordem").drop_duplicates(["k", "numero"])
P = g.pivot(index="k", columns="numero", values=["t", "m"]).dropna()
R = {"trajetorias": len(P)}
# subida por dimensão (0 a 100), com erros-padrão agrupados por professor; dia = data do envio
for x in D:
    g[x + "_n"] = (g[x].astype(float) - g.modalidade.map(lambda v: E[v][0])) / g.modalidade.map(lambda v: E[v][1] - E[v][0]) * 100
Q = g.pivot(index="k", columns="numero", values=[x + "_n" for x in D]).loc[P.index]
dia = P["t"].apply(lambda s: s.dt.date); fx = g.drop_duplicates("k").set_index("k").loc[P.index]


def por_professor(v, gr):
    m = v.mean(); u = (v - m).groupby(gr).sum(); G = len(u); ep = (G / (G - 1) * (u ** 2).sum()) ** .5 / len(v); q = tstud.ppf(.975, G - 1)
    return [round(m, 2), round(m - q * ep, 2), round(m + q * ep, 2)]


R["subida_por_dia"] = {}
for (gg, pp), idx in fx.groupby(["prog", "prot"]).groups.items():
    for x in D:
        v = (Q[x + "_n"][4] - Q[x + "_n"][1]).astype(float).loc[idx]
        dif, igual = (dia[4] > dia[1]).loc[idx], (dia[4] == dia[1]).loc[idx]
        R["subida_por_dia"][f"{gg}|{pp}|{x}"] = {"dias_diferentes": por_professor(v[dif], fx.professorId.loc[idx][dif]), "mesmo_dia": por_professor(v[igual], fx.professorId.loc[idx][igual])}
sd = R["subida_por_dia"].values()
R["subida_por_dia_resumo"] = {"comparacoes": len(sd), "maior_em_dias_diferentes": sum(z["dias_diferentes"][0] > z["mesmo_dia"][0] for z in sd),
                              "claras_dias_diferentes": sum(z["dias_diferentes"][1] > 0 for z in sd), "claras_mesmo_dia": sum(z["mesmo_dia"][1] > 0 for z in sd)}
c = g[g.k.isin(P.index)].groupby(["cpf", "k", "mc"]).ordem.min().reset_index().sort_values(["cpf", "ordem"])
curto = lambda m: "IoD" if "IoD" in m else "P4C" if "P4C" in m else "IA" if "Inteligência Artificial" in m else "outra"
seq = c.assign(x=c.mc.map(curto)).groupby("cpf").x.apply(list)
i2 = seq[seq.map(lambda s: s[:2] == ["IoD", "P4C"])]
R["IoD_P4C"] = {"total": len(i2), "so_as_duas": int(i2.map(lambda s: len(s) == 2).sum()), "seguiram_para_IA": int(i2.map(lambda s: "IA" in s[2:]).sum())}
T = pd.read_csv(corte.TSV / "bol.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
T["prot"] = (T.modalidade == "PAF").map({True: "PAF", False: "PAA"})
ini = T.assign(numero=T.numero.astype(int)).groupby(["bootcampId", "prot", "prog"]).agg(inicio=("createdAt", "min"), ult=("numero", "max")).reset_index()
R["aplicacoes_inicio_mediano"] = {p: sorted(x.inicio)[len(x) // 2][:7] for p, x in ini.groupby("prot")}
R["aplicacoes_sem_quarta_%"] = {f"{p}|{g}": round(100 * (x.ult < 4).mean(), 1) for (p, g), x in ini.groupby(["prot", "prog"])}
(corte.RESULTADOS / f"subida_por_dia_{corte.SUFIXO}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding="utf-8")
print(json.dumps(R, ensure_ascii=False, indent=1, default=int))
