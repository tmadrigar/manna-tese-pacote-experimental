# Regras *anti-gaming*

Os boletins são preenchidos nas escolas, sem pesquisador presente. Antes das análises, três regras fixas examinam o relato da descoberta, o texto em que o aluno conta o que descobriu na missão. Um boletim marcado continua guardado e fica fora das médias, das trajetórias e dos índices. Nenhuma classificação por modelo de linguagem participa dessa seleção.

As regras são aplicadas dentro de cada aplicação, e cada uma examina todos os boletins com relato. Quando um boletim atende a mais de uma, fica registrado o primeiro motivo desta lista.

| Ordem | Regra | Código em `dados/bol.tsv` | Definição |
|---|---|---|---|
| 1 | Autoplágio | `autoplagio` | O mesmo aluno envia o mesmo texto em duas ou mais missões da aplicação. Todas as ocorrências são marcadas. |
| 2 | Cópia coletiva | `copia_coletiva` | O mesmo texto é enviado por dois ou mais alunos diferentes da aplicação. Todas as ocorrências são marcadas. |
| 3 | Ruído de teclado | `ruido` | O texto atende a pelo menos uma das três condições abaixo. |

Condições do ruído de teclado, sobre o texto sem acentos:

1. não tem nenhuma letra, ou tem no máximo duas letras e oito ou mais outros símbolos;
2. tem oito ou mais consoantes seguidas, sem contar números e contando uma vez só a letra repetida três ou mais vezes;
3. tem um trecho de uma a três letras repetido cinco ou mais vezes seguidas e, reduzidas as repetições, sobram menos de três letras.

Nas duas regras de cópia, os textos são comparados exatamente como foram gravados, sem normalização.

Para o corte da tese, as marcas vindas do sistema em produção foram todas zeradas e as três regras foram reaplicadas à base congelada. O resultado, que `analises/03_integridade.py` reproduz a partir da coluna `regra`:

| Regra | Boletins |
|---|---:|
| Autoplágio | 2.049 |
| Ruído de teclado | 551 |
| Cópia coletiva | 319 |
| **Total marcado** | **2.919 de 27.725 (10,5%)** |

Os textos não fazem parte do pacote. Exemplos reais de relatos marcados estão no Capítulo 7 da tese.
