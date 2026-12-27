"""Tese · HT1b: em quantas aplicações do PAA a versão do boletim é a da etapa cadastrada na turma.

Etapas do cadastro: anos iniciais (F1), anos finais (F2), ensino médio, com o profissionalizante e a EJA (EM).
Uma aplicação coincide quando a versão respondida é a de uma das etapas cadastradas na turma.
Uso: python analises/10_versao_por_etapa.py
"""
import csv, json
import pandas as pd
import corte

R = lambda n: pd.read_csv(corte.TSV / n, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
VERSAO = {"ENSINO_INFANTIL": "EI", "FUNDAMENTAL_I": "F1", "FUNDAMENTAL_II": "F2",
          "ENSINO_MEDIO": "EM", "PROFISSIONALIZANTE": "EM", "EJA": "EM"}
b = R("bol.tsv")
b = b[b.modalidade != "PAF"]
assert (b.groupby("bootcampId").modalidade.nunique() == 1).all()
a = b.groupby("bootcampId").agg(versao=("modalidade", "first"), boletins=("id", "size")).reset_index()
e = R("escola.tsv").drop_duplicates("bootcampId").set_index("bootcampId").educationLevels
a["etapas"] = [{VERSAO[x] for x in (json.loads(e.get(i) or "null") or []) if x in VERSAO} for i in a.bootcampId]
a["caso"] = ["sem etapa da educação básica" if not s else "coincide" if v in s else "outra etapa" for v, s in zip(a.versao, a.etapas)]
r = {c: {"aplicacoes": len(g), "boletins": int(g.boletins.sum()), "versoes": g.versao.value_counts().to_dict()} for c, g in a.groupby("caso")}
r["total"] = {"aplicacoes": len(a), "boletins": int(a.boletins.sum())}
r["coincide_pct"] = round(100 * r["coincide"]["aplicacoes"] / len(a), 1)
r["coincide_pct_boletins"] = round(100 * r["coincide"]["boletins"] / r["total"]["boletins"], 1)
saida = corte.RESULTADOS / f"versao_por_etapa_{corte.SUFIXO}.json"
saida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(r, ensure_ascii=False, indent=1))
