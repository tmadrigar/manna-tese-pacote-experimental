# Pacote experimental da tese: Metodologia Manna

Dados pseudonimizados, rotinas de análise e resultados da tese de doutorado

> **Metodologia Manna: avaliação formativa adaptativa e computacional em escala nacional, da residência docente à sala de aula para a Educação 5.0**
>
> Tiago Tadeu Madrigar. Programa de Pós-Graduação em Ciência da Computação, Universidade Estadual de Maringá (UEM), 2026.
> Orientadora: Profa. Dra. Linnyer Beatrys Ruiz Aylon. Coorientador: Prof. Dr. Rodrigo Calvo.

Este repositório permite auditar e repetir as análises das residências Manna BRAx e Manna Champion Chip apresentadas na tese. Os dados vêm do Manna Evidência, o sistema que registra as aplicações da Metodologia Manna nas escolas, no corte congelado de 23 de dezembro de 2026: 27.725 boletins de missão de 2.772 alunos, em 563 aplicações de 114 professores.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `dados/` | Treze tabelas em TSV, uma por instrumento (boletins, rubricas, inventários, avaliações de KDT, equipes, avaliação entre pares), uma dos selos e as de contexto (residentes, primeira oficina, escola e município, gênero, missões por aplicação, quarta missão liberada). O [dicionário de dados](dados/DICIONARIO.md) descreve cada coluna. |
| `analises/` | Os scripts que produzem os números da tese, em Python. |
| `resultados/` | Os resultados agregados que a tese cita, em JSON. |
| `documentacao/` | As [regras *anti-gaming*](documentacao/REGRAS_ANTI_GAMING.md) aplicadas aos boletins. |

## Como reproduzir

Com Python 3.11 ou mais recente:

```bash
pip install -r requirements.txt
python analises/01_analise_residencias.py   # corpus, cascata, perfil, evolução, professor e alunos, KDT, selo, consistência
python analises/02_tabelas_paf_por_micro.py # médias do PAF-5D por microcredencial
python analises/03_integridade.py           # boletins desconsiderados por regra
python analises/04_ritmo_avaliacao.py       # adesão e volume de avaliação ao longo dos meses
python analises/05_robustez_marcados.py     # evolução dos alunos com e sem os boletins desconsiderados
python analises/06_robustez_evolucao.py     # evolução com agrupamento por professor e com todos os boletins válidos
python analises/07_rubrica_teste.py         # rubrica do professor da missão 1 à missão 4
python analises/08_impacto_nas_escolas.py   # respostas do item de Impacto
python analises/09_evolucao_por_etapa.py    # evolução no PAA-5D, separada por etapa de ensino
python analises/10_versao_por_etapa.py      # versão do boletim e etapa cadastrada na turma
python analises/11_subida_por_dia.py        # evolução com os envios em dias diferentes ou no mesmo dia
```

Cada script grava o seu JSON em `resultados/`, com os mesmos números que a tese usa. O `05` compara a sua saída com a do `01`, que por isso roda primeiro.

| Script | Resultado | Onde aparece na tese |
|---|---|---|
| `01_analise_residencias.py` | `residencias_corte23dez.json` | Resumo e Capítulos 1, 4, 7 e 9 a 12 |
| `02_tabelas_paf_por_micro.py` | `paf_por_micro_corte23dez.json` | Capítulo 9 |
| `03_integridade.py` | `integridade_corte23dez.json` | Capítulos 4 e 7 |
| `04_ritmo_avaliacao.py` | `ritmo_avaliacao_corte23dez.json` | Capítulos 9 a 11 |
| `05_robustez_marcados.py` | `robustez_marcados_corte23dez.json` | Capítulo 9 |
| `06_robustez_evolucao.py` | `robustez_evolucao_corte23dez.json` | Capítulo 9 |
| `07_rubrica_teste.py` | `rubrica_teste_corte23dez.json` | Capítulo 9 |
| `08_impacto_nas_escolas.py` | `impacto_nas_escolas_corte23dez.json` | Capítulos 6 e 9 |
| `09_evolucao_por_etapa.py` | `evolucao_por_etapa_corte23dez.json` | Capítulo 9 |
| `10_versao_por_etapa.py` | `versao_por_etapa_corte23dez.json` | Capítulo 9 |
| `11_subida_por_dia.py` | `subida_por_dia_corte23dez.json` | Capítulos 9 e 10 |

Os scripts são os usados na tese, com as adaptações necessárias aos dados públicos: as pastas, indicadas em `corte.py`; a ordem cronológica, que no `01` e no `11` usa a coluna `ordem` no lugar do horário, retirado dos dados; e a retirada de duas contas: no `08`, a que precisava do cadastro dos alunos, e, no `11`, a que precisava do horário.

O arquivo `resultados/tempo_entre_missoes_corte23dez.json` traz o tempo entre o primeiro e o quarto boletim e o avanço em cada faixa (Capítulo 9). Ele entra só como resultado agregado, porque a conta usa o horário dos envios.

O arquivo `resultados/cruzamento_mannaid_evidencia.json` traz o cruzamento entre o MannaID, o sistema da fase inaugural, e o Manna Evidência. Ele sustenta o Capítulo 10 e entra só como resultado agregado: o pareamento dos professores usa nome e e-mail, que não podem ser publicados. Nesse arquivo, `alunos_alcancados` soma os alunos de cada professor, e os 6 alunos com dois professores contam duas vezes; o total sem repetição, 2.610, está em `alunos_de_professores_do_museu`.

A contagem dos inventários reaproveitados (Capítulo 7) não tem script no pacote. Os 2.052 alunos com trajetória completa (Capítulo 4) saem de `dados/bol.tsv`. As parcelas de boletins utilizáveis por etapa (Capítulo 9) saem da soma dos blocos `micro` de `residencias_corte23dez.json`.

O script `analises/00_exportar_dados.py` mostra como as tabelas de `dados/` foram geradas a partir da base privada. Ele não roda fora do ambiente do autor.

## O selo

A taxa do selo aparece de duas formas em `residencias_corte23dez.json`: sobre todas as matrículas e sobre as aplicações em que o professor já tinha liberado a quarta missão (ou em que ela já tinha sido respondida: em 2 aplicações, a missão foi fechada depois dos envios). O aluno só responde à quarta missão, e só conquista o selo, depois dessa liberação. Os selos concedidos pela regra vêm da tabela gravada pelo Manna Evidência (`dados/selo.tsv`).

## Privacidade

Os alunos são, em sua maioria, crianças e adolescentes. Por isso:

- todos os identificadores (aluno, CPF, professor, aplicação, equipe, escola, município e cada registro) foram trocados por códigos em ordem sorteada, sem tabela de correspondência;
- as datas não têm horário;
- nenhum texto escrito por alunos ou professores foi incluído, nem nome, e-mail ou CPF;
- o município aparece só como código; o estado aparece como cadastrado pela escola.

O exportador verifica, ao final, que nenhum número de 11 dígitos nem identificador do sistema sobrou nas tabelas.

## O que não está aqui

O código-fonte do Manna Evidência e do MannaID não faz parte do pacote, porque os sistemas estão em processo de registro de software. Os algoritmos que a tese usa (índices do Manna Analytics, inventário único, distribuição da avaliação entre pares, selo, insígnias e regras *anti-gaming*) estão descritos em pseudocódigo no Capítulo 7 da tese.

## Licenças

O código da pasta `analises/` está sob a licença MIT ([LICENSE](LICENSE)). Os dados, os resultados e a documentação estão sob a licença Creative Commons Atribuição 4.0 Internacional ([LICENCA-DADOS](LICENCA-DADOS)).

## Como citar

MADRIGAR, Tiago Tadeu. **Metodologia Manna**: avaliação formativa adaptativa e computacional em escala nacional, da residência docente à sala de aula para a Educação 5.0. 2026. Tese (Doutorado em Ciência da Computação) – Universidade Estadual de Maringá, Maringá, 2026.

Os metadados de citação estão em [CITATION.cff](CITATION.cff).
