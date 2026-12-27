"""Identificação do corte e pastas do pacote; os outros scripts leem tudo daqui."""
from pathlib import Path

DATA = "2026-12-23"
SUFIXO = "corte23dez"
_RAIZ = Path(__file__).resolve().parent.parent
TSV = _RAIZ / "dados"
RESULTADOS = _RAIZ / "resultados"
RESIDENCIAS = RESULTADOS / f"residencias_{SUFIXO}.json"
