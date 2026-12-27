# Dicionário de dados

Corte congelado do Manna Evidência em 23 de dezembro de 2026, residências Manna BRAx e Manna Champion Chip. Todas as tabelas são TSV em UTF-8, com cabeçalho. `NULL` indica campo sem valor.

## Códigos

Os identificadores foram trocados por códigos em ordem sorteada; o número do código não tem relação com o valor original. O mesmo código aponta para a mesma entidade em todas as tabelas.

| Prefixo | Entidade |
|---|---|
| `B` | boletim de missão |
| `A` | aluno no sistema (um cadastro por turma) |
| `E` | estudante (a mesma pessoa em mais de uma turma ou microcredencial) |
| `C` | aplicação de uma microcredencial numa turma (no banco, `bootcamp`) |
| `P` | professor residente |
| `Q` | equipe |
| `S` | escola |
| `U` | município |
| `I` | inventário inicial |
| `R` | rubrica do professor |
| `K` | avaliação de KDT |

Datas estão no formato `AAAA-MM-DD`, sem horário. Onde a ordem cronológica importa, a coluna `ordem` dá a posição do registro pelo horário original (1 = o mais antigo).

## Protocolos e escalas

Cada aplicação usa um protocolo de boletim, indicado em `modalidade`:

| Protocolo | Etapa | Escala das dimensões |
|---|---|---|
| `PAF` | PAF-5D, protocolo das microcredenciais de IoD, P4C e Eletrônica Digital II | 2 a 5 (14 boletins, de maio e junho de 2026, têm algum valor 1, levado a 0 na escala de 0 a 100) |
| `EM` | PAA-5D, ensino médio | 2 a 5 |
| `F2` | PAA-5D, anos finais do ensino fundamental | 1 a 4 |
| `F1` | PAA-5D, anos iniciais do ensino fundamental | 1 a 3 |

Para comparar protocolos, os scripts levam cada resposta a uma escala de 0 a 100 pela amplitude da escala do protocolo.

## `bol.tsv`: boletins de missão

Um boletim por aluno e missão. 27.725 linhas.

| Coluna | Descrição |
|---|---|
| `id` | código do boletim (`B`) |
| `alunoId` | código do aluno no sistema (`A`) |
| `cpf` | código do estudante (`E`); o CPF original não está no pacote |
| `bootcampId` | código da aplicação (`C`) |
| `professorId` | código do professor (`P`) |
| `mc` | nome da microcredencial |
| `prog` | residência: `MannaBRAx 2` ou `Manna Champion CHIP` |
| `modalidade` | protocolo da aplicação: `PAF`, `EM`, `F2` ou `F1` |
| `paaModalidade` | etapa do PAA-5D (`NULL` no PAF) |
| `numero` | missão, de 1 a 4 |
| `exploracao`, `experimentacao`, `reflexao`, `colaboracao`, `impacto` | autoavaliação do aluno nas cinco dimensões |
| `engajamento` | item de engajamento, de 2 a 5 (só no PAF; `NULL` no PAA) |
| `suspeito` | 1 se o boletim foi desconsiderado por uma regra *anti-gaming* |
| `regra` | regra que marcou o boletim: `autoplagio`, `copia_coletiva` ou `ruido` (vazio se nenhuma) |
| `createdAt` | data do envio |
| `ordem` | posição cronológica do envio |

O item de Impacto entrou no boletim no fim de junho de 2026. Os boletins anteriores receberam a nota por uma coleta retroativa, e por isso as análises do Impacto começam em 30/06/2026: a evolução (`01`) usa as trajetórias iniciadas a partir desse dia, e as respostas ao item (`08`), os boletins enviados a partir dele.

## `rub.tsv`: rubricas do professor

Uma rubrica por equipe e missão, na escala de 1 a 5.

| Coluna | Descrição |
|---|---|
| `id` | código da rubrica (`R`) |
| `equipeId` | código da equipe (`Q`) |
| `bootcampId` | código da aplicação (`C`) |
| `numero` | missão, de 1 a 4 |
| `professorId` | código do professor (`P`) |
| `exploracao`, `experimentacao`, `reflexao`, `colaboracao` | nota do professor em cada dimensão |
| `impacto` | sempre `NULL`: a rubrica avalia só as quatro dimensões de processo |
| `createdAt` | data |

## `eq.tsv`: alunos em equipes

Inclui alunos que estão numa equipe e não enviaram boletim; o mesmo vale para `pares.tsv` e `inv.tsv`.

| Coluna | Descrição |
|---|---|
| `alunoId` | código do aluno (`A`) |
| `equipeId` | código da equipe (`Q`) |
| `bootcampId` | código da aplicação (`C`) |

## `pares.tsv`: avaliação entre pares

Uma linha por avaliação feita por um aluno sobre um colega da equipe.

| Coluna | Descrição |
|---|---|
| `avaliadorId` | código do aluno que avaliou (`A`) |
| `avaliadoId` | código do colega avaliado (`A`) |
| `bootcampId` | código da aplicação (`C`) |

## `inv.tsv`: inventários iniciais

| Coluna | Descrição |
|---|---|
| `id` | código do inventário (`I`) |
| `alunoId` | código do aluno (`A`) |
| `bootcampId` | código da aplicação (`C`) |
| `paaModalidade` | etapa registrada no inventário; `NULL` quando não há etapa. Pode diferir do protocolo da aplicação, porque o sistema reaproveita a resposta do aluno a um inventário anterior. O protocolo da aplicação está em `modalidade`, em `bol.tsv` |
| `exploracao`, `experimentacao`, `reflexao`, `colaboracao`, `impacto` | média dos itens de cada dimensão no inventário |
| `createdAt` | data |
| `ordem` | posição cronológica do registro |

## `kdt.tsv`: avaliação dos kits pelos alunos

| Coluna | Descrição |
|---|---|
| `id` | código da avaliação (`K`) |
| `alunoId` | código do aluno (`A`) |
| `bootcampId` | código da aplicação (`C`) |
| `tipo` | quem avaliou (`ALUNO`) |
| `kdt` | nome do kit, como está no cadastro (`KDT - Manna CuriosaMemte` é o KDT Manna CuriosaMente) |
| `motivacao`, `curiosidade`, `diversao`, `aprendizagemPratica`, `facilitacaoConceitos`, `aplicacaoConhecimento`, `impactoDesempenho`, `integracaoProfessor` | itens de 1 a 5 |
| `essencialAprendizagem` | o kit foi essencial para aprender: `SIM`, `TALVEZ` ou `NAO` |
| `recomendaria` | recomendaria o kit a outros: `SIM`, `TALVEZ` ou `NAO` |
| `createdAt` | data |
| `ordem` | posição cronológica do registro |

Uma linha por aluno, aplicação e kit. Em algumas aplicações há dois kits, e o aluno avalia cada um; nenhum aluno avaliou o mesmo kit duas vezes na mesma aplicação.

## `selo.tsv`: selos concedidos

Uma linha por selo concedido pela regra do sistema, por aluno e aplicação: inventário, boletins e avaliação dos KDTs completos. Em 4 selos, não há inventário nessa aplicação. Ficaram fora 4 selos registrados manualmente, de alunos sem boletim na aplicação, que não entram nas taxas.

| Coluna | Descrição |
|---|---|
| `alunoId` | código do aluno (`A`) |
| `bootcampId` | código da aplicação (`C`) |

## `m4lib.tsv`: quarta missão liberada

| Coluna | Descrição |
|---|---|
| `bootcampId` | código da aplicação (`C`) |
| `liberada` | 1 se a quarta missão estava aberta para os alunos no corte. O script `01` conta também como liberada a aplicação fechada que já tem boletins da quarta missão |

## `membros.tsv`: residentes

| Coluna | Descrição |
|---|---|
| `userId` | código do professor (`P`) |
| `prog` | residência: `BRAx` ou `Chip` |
| `ativo` | 1 se o cadastro do residente estava ativo no corte |

## `oficinas.tsv`: primeira oficina

| Coluna | Descrição |
|---|---|
| `professorId` | código do professor (`P`) |
| `primeira` | data da primeira oficina registrada nas residências |

## `escola.tsv`: escola e município de cada aplicação

| Coluna | Descrição |
|---|---|
| `bootcampId` | código da aplicação (`C`) |
| `escolaId` | código da escola (`S`) |
| `city` | código do município (`U`) |
| `state` | estado, como cadastrado pela escola (sigla ou nome) |
| `educationLevels` | etapas de ensino da turma (15 aplicações não têm esse dado; 3 delas também não têm escola e estado) |

## `genero.tsv`: gênero do estudante

Gênero pelo cadastro escolar, para 2.771 dos 2.772 estudantes do corpus; um não tem esse dado no cadastro.

| Coluna | Descrição |
|---|---|
| `cpf` | código do estudante (`E`) |
| `gender` | `FEMININO` ou `MASCULINO` |

## `nmiss.tsv`: missões por aplicação

| Coluna | Descrição |
|---|---|
| `bootcampId` | código da aplicação (`C`) |
| `n_miss` | número de missões cadastradas (4 em todas) |
