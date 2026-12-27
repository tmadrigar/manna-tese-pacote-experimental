"""Robustez: a evolução se mantém quando os boletins marcados pelas regras entram?

Executa o script 01 duas vezes, mudando só o filtro (sem os marcados, que é a análise da tese,
e com eles), e grava a comparação em resultados/robustez_marcados_<corte>.json (só agregados).
Não altera o JSON oficial das residências.
"""
import contextlib
import io
import json
import tempfile
from pathlib import Path

import corte

AQUI = Path(__file__).resolve().parent
ORIGINAL = (AQUI / "01_analise_residencias.py").read_text(encoding="utf-8")
FILTRO = "L = bol[bol.suspeito == 0].copy()"
SAIDA = "OUT = corte.RESIDENCIAS"


def rodar(com_marcados):
    assert ORIGINAL.count(FILTRO) == 1 and ORIGINAL.count(SAIDA) == 1
    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / "r.json"
        fonte = ORIGINAL.replace(SAIDA, f"OUT = __import__('pathlib').Path({str(destino)!r})")
        if com_marcados:
            fonte = fonte.replace(FILTRO, "L = bol.copy()")
        with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
            exec(compile(fonte, "01", "exec"), {"__file__": str(AQUI / "01_analise_residencias.py"), "__name__": "__main__"})
        return json.loads(destino.read_text(encoding="utf-8"))


def main():
    sem, com = rodar(False), rodar(True)
    oficial = json.loads(corte.RESIDENCIAS.read_text(encoding="utf-8"))
    if sem["evolucao"] != oficial["evolucao"]:
        raise SystemExit("a rodada sem marcados não reproduz o JSON oficial")
    linhas = []
    for prog in ("BRAx", "Chip"):
        for prot in ("PAF", "PAA_norm"):
            a, b = sem["evolucao"][prog][prot], com["evolucao"][prog][prot]
            for dim, v in a["dims"].items():
                if "modelo" not in v:
                    continue
                s, c = v["modelo"], b["dims"][dim]["modelo"]
                linhas.append({"programa": prog, "protocolo": prot[:3], "dimensao": dim,
                               "sem": s[:3], "com": c[:3], "diferenca": round(c[0] - s[0], 3),
                               "mesma_conclusao": (s[1] > 0) == (c[1] > 0) and (s[0] > 0) == (c[0] > 0),
                               "traj_sem": a["trajetorias"], "traj_com": b["trajetorias"]})
    dist = {k: {"sem": [v["dist_m1"], v["dist_m4"], v["dist_queda_p"]],
                "com": [com["professor_alunos"][k][x] for x in ("dist_m1", "dist_m4", "dist_queda_p")]}
            for k, v in sem["professor_alunos"].items()}
    saida = {"corte": corte.DATA, "evolucao_m1_m4_modelo": linhas, "distancia_professor_aluno": dist}
    (corte.RESULTADOS / f"robustez_marcados_{corte.SUFIXO}.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    for l in linhas:
        print(f"{l['programa']:5} {l['protocolo']} {l['dimensao']:15} sem {l['sem']}  com {l['com']}  dif {l['diferenca']:+}  {'igual' if l['mesma_conclusao'] else 'MUDA'}  traj {l['traj_sem']}->{l['traj_com']}")
    for k, v in dist.items():
        print("dist", k, v)


if __name__ == "__main__":
    main()
