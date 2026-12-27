"""Tese · a dimensão Impacto nos boletins das residências (Capítulos 6 e 9).

Parcela de respostas na parte de cima da escala (PAF e ensino médio: 4 ou 5; anos finais: 3 ou 4; anos iniciais: 3),
nos boletins criados desde a entrada do item no boletim, sem os desconsiderados pelas regras anti-gaming.
Grava resultados/impacto_nas_escolas_<corte>.json (só agregados; nenhum dado pessoal).

Uso: python analises/08_impacto_nas_escolas.py
"""
import csv
import json

import pandas as pd

import corte

D5 = ["exploracao", "experimentacao", "reflexao", "colaboracao", "impacto"]
DESDE = "2026-06-30"          # primeiro dia inteiro com o item no boletim
CIMA = {"PAF": 4, "EM": 4, "F2": 3, "F1": 3}


def ler(nome):
    return pd.read_csv(corte.TSV / f"{nome}.tsv", sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False).replace("NULL", "")


b = ler("bol")
print({c: b[c].value_counts().to_dict() for c in ("modalidade", "paaModalidade", "suspeito")})
b["escala"] = [p if p else "PAF" for p in b.paaModalidade]
b.loc[b.modalidade.str.contains("PAF"), "escala"] = "PAF"
for d in D5:
    b[d] = pd.to_numeric(b[d], errors="coerce")
R = {}
for nome, filtro in (("todos", b.suspeito.notna()), ("sem_desconsiderados", b.suspeito.isin(["0", "", "false"]))):
    x = b[filtro & (b.createdAt >= DESDE)].dropna(subset=D5)
    lim = x.escala.map(CIMA)
    assert lim.notna().all(), x.escala.unique()
    R[nome] = {"boletins": len(x), "alunos_cpf": x.cpf.nunique(), "boletins_por_escala": x.escala.value_counts().to_dict(),
               "parte_de_cima_%": {d: round(100 * (x[d] >= lim).mean(), 1) for d in D5}}

(corte.RESULTADOS / f"impacto_nas_escolas_{corte.SUFIXO}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(R, ensure_ascii=False, indent=1))
