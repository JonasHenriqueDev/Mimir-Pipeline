## 4.3 APONTAMENTOS NA VERSÃO INICIAL

Esta seção e as seguintes apresentam a repetição 1 das duas condições nos nove repositórios, concluída em 5 de dezembro de 2026. Todas as execuções terminaram por um dos critérios de parada previstos, sem falhas de infraestrutura, e todos os pares foram incluídos na comparação. A repetição 2, concluída na mesma data, é apresentada na seção 4.8, que compara as duas repetições e agrega os resultados pela média das repetições de cada repositório, conforme a seção 3.7.

Na versão inicial, a análise registrou 2.646 apontamentos de manutenibilidade nos nove repositórios, com estimativa de esforço de remediação de 17.341 minutos. A Tabela 2 mostra a distribuição por projeto e severidade. As quantidades variaram de 26 apontamentos, no zustand, a 916, no jsoup, o que impede comparar diretamente as linguagens pela contagem bruta, conforme discutido na seção 2.2. A severidade CRITICAL concentrou 788 apontamentos (29,8%), e a BLOCKER, 35 (1,3%).

[TABELA 2 – Apontamentos de manutenibilidade na versão inicial, por severidade]
| Linguagem | Repositório | Total | BLOCKER | CRITICAL | MAJOR | MINOR | INFO | Esforço (min) |
|---|---|---|---|---|---|---|---|---|
| Java | jsoup | 916 | 27 | 402 | 224 | 170 | 93 | 5.564 |
| Java | JustAuth | 297 | 4 | 181 | 79 | 18 | 15 | 1.990 |
| Java | Mybatis-PageHelper | 169 | 2 | 36 | 87 | 41 | 3 | 1.804 |
| TypeScript | lossless-cut | 368 | 0 | 28 | 81 | 204 | 55 | 1.780 |
| TypeScript | NextChat | 527 | 0 | 38 | 227 | 255 | 7 | 3.530 |
| TypeScript | zustand | 26 | 1 | 2 | 11 | 10 | 2 | 150 |
| Python | Agent-Reach | 168 | 1 | 43 | 121 | 3 | 0 | 1.277 |
| Python | flask | 77 | 0 | 12 | 60 | 5 | 0 | 414 |
| Python | hackingtool | 98 | 0 | 46 | 44 | 8 | 0 | 832 |
| Total | — | 2.646 | 35 | 788 | 934 | 714 | 175 | 17.341 |
Fonte: Elaboração própria (2026), com dados do SonarQube.

Como a fila de correção é ordenada por severidade, as oito tentativas de cada execução recaíram sobre poucas regras de cada projeto. Nas 133 tentativas de correção das duas condições, 20 regras foram tratadas, e seis delas reuniram 88 tentativas (66,2%): duplicação de literais em Python (python:S1192) e em Java (java:S1192), nomenclatura de constantes em Java (java:S115), membros com nomes que diferem apenas por maiúsculas (java:S1845), complexidade cognitiva em TypeScript (typescript:S3776) e declaração de variáveis com var (typescript:S3504).

## 4.4 COMPARAÇÃO ENTRE AS CONDIÇÕES

A Tabela 3 apresenta os resultados de cada repositório. A condição A resolveu 50 apontamentos e a condição B, 49, o que corresponde a 1,9% do total inicial em ambas. Nenhuma execução terminou com apontamentos novos na reanálise final, e a reanálise final coincidiu com a última versão aceita em todas as execuções. Em seis repositórios, as duas condições resolveram a mesma quantidade de apontamentos; o JustAuth teve três apontamentos resolvidos a menos na condição B, enquanto lossless-cut e zustand tiveram um a mais.

[TABELA 3 – Resultados por repositório nas condições A e B (repetição 1)]
| Repositório | Inicial | Resolvidos A | Resolvidos B | Redução A (%) | Redução B (%) | Tentativas A | Tentativas B | Rejeitadas A | Rejeitadas B | Esforço reduzido A (min) | Esforço reduzido B (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| jsoup | 916 | 3 | 3 | 0,3 | 0,3 | 8 | 8 | 5 | 5 | 30 | 30 |
| JustAuth | 297 | 4 | 1 | 1,3 | 0,3 | 8 | 8 | 4 | 7 | 8 | 2 |
| Mybatis-PageHelper | 169 | 7 | 7 | 4,1 | 4,1 | 8 | 8 | 1 | 1 | 53 | 53 |
| lossless-cut | 368 | 7 | 8 | 1,9 | 2,2 | 8 | 8 | 1 | 0 | 103 | 123 |
| NextChat | 527 | 8 | 8 | 1,5 | 1,5 | 8 | 8 | 0 | 0 | 40 | 40 |
| zustand | 26 | 7 | 8 | 26,9 | 30,8 | 8 | 8 | 1 | 0 | 30 | 75 |
| Agent-Reach | 168 | 8 | 8 | 4,8 | 4,8 | 8 | 8 | 0 | 0 | 56 | 56 |
| flask | 77 | 2 | 2 | 2,6 | 2,6 | 8 | 3 | 6 | 0 | 29 | 24 |
| hackingtool | 98 | 4 | 4 | 4,1 | 4,1 | 6 | 4 | 2 | 0 | 27 | 27 |
| Total | 2.646 | 50 | 49 | 1,9 | 1,9 | 70 | 63 | 20 | 13 | 376 | 430 |
Fonte: Elaboração própria (2026).

A Tabela 4 resume as diferenças pareadas entre os repositórios. A mediana da diferença foi zero para os apontamentos resolvidos, a redução relativa, o esforço reduzido e as tentativas de correção. A média da redução relativa foi de 5,3% na condição A e de 5,6% na condição B; essa média é influenciada pelo zustand, cuja contagem inicial pequena faz cada apontamento resolvido equivaler a 3,8 pontos percentuais. A diferença média de 6 minutos no esforço reduzido também decorre principalmente do zustand, em que a condição B resolveu um apontamento a mais e a diferença de esforço reduzido chegou a 45 minutos.

[TABELA 4 – Diferenças pareadas entre as condições (B − A), por repositório]
| Medida | Média A | Média B | Média da diferença | Desvio-padrão da diferença | Mediana da diferença | Mínimo | Máximo |
|---|---|---|---|---|---|---|---|
| Apontamentos resolvidos | 5,6 | 5,4 | −0,1 | 1,2 | 0 | −3 | 1 |
| Redução relativa (%) | 5,3 | 5,6 | 0,3 | 1,4 | 0 | −1,0 | 3,8 |
| Esforço reduzido (min) | 41,8 | 47,8 | 6,0 | 16,4 | 0 | −6 | 45 |
| Tentativas de correção | 7,8 | 7,0 | −0,8 | 1,7 | 0 | −5 | 0 |
| Tentativas rejeitadas | 2,2 | 1,4 | −0,8 | 2,4 | 0 | −6 | 3 |
| Chamadas de classificação | 0 | 13,7 | 13,7 | 17,4 | 8 | 5 | 60 |
| Tokens processados (mil) | 166,7 | 420,7 | 254,0 | 307,5 | 167,4 | 66,8 | 1.068,2 |
| Duração ativa (min) | 9,8 | 11,1 | 1,3 | 2,2 | 1,1 | −1,6 | 6,2 |
Fonte: Elaboração própria (2026).
Nota: n = 9 repositórios.

Quanto à severidade dos apontamentos remanescentes, a condição A reduziu os apontamentos BLOCKER de 35 para 31 e os CRITICAL de 788 para 747; na condição B, esses valores passaram a 32 e 749. Entre os apontamentos resolvidos, 41 eram CRITICAL na condição A e 39 na condição B. As demais severidades variaram no máximo em seis apontamentos.

As execuções da condição A pararam por atingir o limite de oito tentativas em oito repositórios e por ausência de progresso no hackingtool. Na condição B, o limite de tentativas encerrou sete execuções, a ausência de progresso encerrou a do hackingtool e o esgotamento do orçamento de classificação encerrou a do flask, após três tentativas de correção. O custo computacional foi maior na condição B: o total de tokens processados passou de 1,50 milhão para 3,79 milhões, e a duração ativa somada passou de 87,9 para 99,6 minutos. As pausas por limite de uso da assinatura, que totalizaram 8 horas na condição B, foram descontadas da duração ativa.

## 4.5 DECISÕES DO FILTRO

Na condição B, 97 apontamentos distintos foram classificados antes da correção: 62 como pertinentes, 35 como falsos positivos e nenhum como inconclusivo. A Tabela 5 mostra que as decisões de falso positivo se concentraram no flask, com 32 casos, enquanto nos demais oito repositórios foram 3 entre 63 apontamentos classificados.

[TABELA 5 – Decisões do filtro na condição B (repetição 1)]
| Repositório | Classificados | Pertinentes | Falsos positivos | Inconclusivos | Chamadas de classificação |
|---|---|---|---|---|---|
| jsoup | 9 | 8 | 1 | 0 | 9 |
| JustAuth | 8 | 8 | 0 | 0 | 8 |
| Mybatis-PageHelper | 8 | 8 | 0 | 0 | 8 |
| lossless-cut | 8 | 8 | 0 | 0 | 8 |
| NextChat | 8 | 8 | 0 | 0 | 8 |
| zustand | 9 | 8 | 1 | 0 | 9 |
| Agent-Reach | 8 | 8 | 0 | 0 | 8 |
| flask | 34 | 2 | 32 | 0 | 60 |
| hackingtool | 5 | 4 | 1 | 0 | 5 |
| Total | 97 | 62 | 35 | 0 | 123 |
Fonte: Elaboração própria (2026).

No flask, 31 dos 32 descartes referem-se à regra python:S6796, que recomenda a sintaxe de parâmetros de tipo genérico introduzida no Python 3.12. As justificativas do filtro indicaram que o projeto declara suporte a partir do Python 3.11, no arquivo pyproject.toml e nos ambientes de teste, versão em que essa sintaxe não existe. A análise foi configurada com a propriedade sonar.python.version igual a 3.12, versão do ambiente de execução, configuração mantida nas duas condições. Como os apontamentos descartados permaneceram na reanálise e voltaram a ser classificados na iteração seguinte, as 34 classificações da primeira iteração e as 26 da segunda esgotaram o limite de 60 chamadas.

O Quadro 5 relaciona os apontamentos descartados pelo filtro ao que ocorreu com os mesmos apontamentos na condição A. Em oito tentativas da condição A, sobre apontamentos que a condição B descartou, o modelo não propôs alteração. Em três casos, porém, a condição A produziu uma correção aprovada na construção, nos testes e na reanálise para um apontamento que o filtro classificou como falso positivo.

[QUADRO 5 – Apontamentos descartados na condição B e desfecho na condição A]
| Repositório | Regra | Descartes em B | Desfecho em A | Justificativa registrada pelo filtro |
|---|---|---|---|---|
| flask | python:S6796 | 31 | 6 tentativas sem alteração proposta | Sintaxe exige Python 3.12; projeto suporta 3.11 |
| flask | python:S5747 | 1 | 1 correção aceita | raise protegido por condição que garante exceção ativa |
| hackingtool | python:S5754 | 1 | 2 tentativas sem alteração proposta | Captura de SystemExit intencional, documentada em comentário |
| jsoup | java:S128 | 1 | 1 correção aceita | Continuação do switch intencional e comentada |
| zustand | typescript:S3516 | 1 | 1 correção aceita | Retorno varia com o resultado de set |
Fonte: Elaboração própria (2026).

A precisão dos descartes, a proporção de falsos positivos identificados e a proporção de apontamentos pertinentes descartados dependem da classificação de referência descrita na seção 3.4.3. Conforme o protocolo, foi sorteada uma amostra de 49 apontamentos da condição B, com até cinco descartados e até cinco mantidos por repositório, apresentados sem a decisão do filtro. [PENDENTE: classificação de referência pelo pesquisador; após o preenchimento, informar a precisão dos descartes, a proporção de falsos positivos identificados e a proporção de pertinentes descartados, com ponderação pelos estratos.]

## 4.6 VERIFICAÇÕES FUNCIONAIS E TENTATIVAS NÃO ACEITAS

A construção e os testes de referência foram aprovados na versão inicial de todos os repositórios. Na repetição 1, nenhuma das 133 tentativas de correção falhou na construção ou nos testes, nas duas condições. Das tentativas, 99 foram aceitas, 33 foram rejeitadas e uma foi interrompida pelo limite de chamadas de classificação. Entre as rejeitadas, 28 corresponderam a respostas sem alteração de código e 5 a propostas que removeram o apontamento-alvo, mas produziram novos apontamentos na reanálise. A Tabela 6 apresenta os desfechos por regra.

[TABELA 6 – Desfecho das tentativas de correção por regra (condições A e B)]
| Regra | Descrição | Tentativas | Aceitas | Sem alteração | Novos apontamentos |
|---|---|---|---|---|---|
| python:S1192 | Literais de texto duplicados | 22 | 22 | 0 | 0 |
| java:S115 | Nomes de constantes fora da convenção | 16 | 5 | 9 | 2 |
| java:S1845 | Membros com nomes que diferem só por maiúsculas | 14 | 5 | 8 | 1 |
| typescript:S3776 | Complexidade cognitiva elevada | 14 | 13 | 0 | 1 |
| java:S1192 | Literais de texto duplicados | 12 | 12 | 0 | 0 |
| typescript:S3504 | Variáveis declaradas com var | 10 | 10 | 0 | 0 |
| python:S6796 | Funções genéricas sem a sintaxe de parâmetros de tipo | 7 | 0 | 6 | 0 |
| typescript:S1186 | Funções vazias | 6 | 6 | 0 | 0 |
| typescript:S2004 | Funções aninhadas em excesso | 6 | 5 | 0 | 1 |
| typescript:S1121 | Atribuições em subexpressões | 6 | 6 | 0 | 0 |
| Outras dez regras | — | 20 | 15 | 5 | 0 |
| Total | — | 133 | 99 | 28 | 5 |
Fonte: Elaboração própria (2026).
Nota: a tentativa restante de python:S6796 foi interrompida pelo limite de classificação.

As respostas sem alteração concentraram-se em regras cuja correção exigiria mudar elementos públicos. Nas explicações registradas, o modelo justificou a ausência de proposta pela quebra de compatibilidade da interface pública de bibliotecas, como a renomeação de constantes de enumeração no JustAuth (java:S115), de métodos e campos no jsoup (java:S1845), a remoção de clone no jsoup (java:S2975) e a conversão de uma interface de constantes no Mybatis-PageHelper (java:S1214). No jsoup, a explicação mencionou ainda a verificação de compatibilidade binária configurada no projeto. Nas regras python:S6796 e python:S5754, a justificativa foi a versão do Python suportada e o comportamento intencional do código. Como a política de aceitação exige a remoção do apontamento-alvo, essas respostas foram rejeitadas sem alterar o código.

Na repetição 1, a ausência de falhas nos testes indica que nenhuma regressão foi detectada pelas verificações disponíveis. Essa evidência é limitada à cobertura dos testes de cada projeto, conforme Smith et al. (2015). Entre as 99 alterações aceitas, 34 trataram de literais duplicados, e 17 de complexidade cognitiva, regra cuja correção reorganiza o fluxo das funções e, por isso, depende mais dessa cobertura.

## 4.7 EXPLICAÇÕES DAS ALTERAÇÕES

Todas as 99 propostas aceitas foram acompanhadas de explicação, com mediana de 62 palavras, variando de 26 a 139. Embora os prompts estivessem em português, 22 das explicações das propostas aceitas foram redigidas em inglês. Nas 123 classificações do filtro, 35 justificativas também foram redigidas em inglês. Essa variação de idioma não afetou a validação das respostas, mas é relevante para o uso das explicações por desenvolvedores que leem apenas português.

Para a inspeção técnica prevista na seção 3.4.3, foi sorteada uma amostra estratificada por regra de 53 propostas, até três por execução da repetição 1, com a diferença de código e a explicação correspondente. [PENDENTE: inspeção técnica pelo pesquisador quanto ao atendimento ao apontamento, a mudanças fora do necessário e à correspondência entre explicação e diferença; após o preenchimento, apresentar as frequências de conformidades, inconsistências, omissões e casos inconclusivos.]

## 4.8 REPETIÇÃO 2 E ESTABILIDADE DOS RESULTADOS

A repetição 2 foi concluída em 5 de dezembro de 2026, com os mesmos commits e parâmetros do Quadro 4. As 18 execuções terminaram por critérios de parada previstos, sem falhas de infraestrutura, e todos os pares foram incluídos. Os motivos de parada repetiram os da repetição 1: na condição A, oito execuções terminaram pelo limite de tentativas e uma por ausência de progresso; na condição B, sete pelo limite de tentativas, uma por ausência de progresso e uma, no flask, pelo esgotamento do orçamento de classificação. A Tabela 7 compara os apontamentos resolvidos nas duas repetições.

[TABELA 7 – Apontamentos resolvidos por repositório nas duas repetições]
| Repositório | A (rep. 1) | A (rep. 2) | B (rep. 1) | B (rep. 2) | Média A | Média B | Diferença (B − A) |
|---|---|---|---|---|---|---|---|
| JustAuth | 4 | 2 | 1 | 2 | 3,0 | 1,5 | −1,5 |
| Mybatis-PageHelper | 7 | 7 | 7 | 7 | 7,0 | 7,0 | 0,0 |
| jsoup | 3 | 5 | 3 | 3 | 4,0 | 3,0 | −1,0 |
| NextChat | 8 | 8 | 8 | 8 | 8,0 | 8,0 | 0,0 |
| zustand | 7 | 8 | 8 | 7 | 7,5 | 7,5 | 0,0 |
| lossless-cut | 7 | 8 | 8 | 8 | 7,5 | 8,0 | 0,5 |
| Agent-Reach | 8 | 8 | 8 | 8 | 8,0 | 8,0 | 0,0 |
| hackingtool | 4 | 4 | 4 | 4 | 4,0 | 4,0 | 0,0 |
| flask | 2 | 2 | 2 | 2 | 2,0 | 2,0 | 0,0 |
| Total | 50 | 52 | 49 | 49 | 51,0 | 49,0 | −2,0 |
Fonte: Elaboração própria (2026).
Nota: a diferença é calculada sobre a média das duas repetições de cada repositório.

Os totais foram próximos nas duas repetições: a condição A resolveu 50 e 52 apontamentos, e a condição B, 49 em ambas. Em cinco dos nove repositórios, as quatro execuções resolveram o mesmo número de apontamentos, e as diferenças entre repetições, concentradas no JustAuth, no jsoup, no zustand e no lossless-cut, foram de até dois apontamentos. Com a média das repetições por repositório, a diferença pareada B − A teve média de −0,2 apontamento, mediana zero e amplitude de −1,5 a 0,5; a redução relativa média foi de 5,5% na condição A e de 5,4% na condição B. A redução do esforço estimado somou 833 minutos na condição A e 864 minutos na condição B, nas duas repetições.

A repetição 2 teve a única falha de verificação da coleta. No jsoup, na condição A, a proposta para um apontamento de java:S1845 tornou privado um campo da classe Token.Character acessado por outras classes do mesmo pacote, e a compilação falhou. A tentativa foi rejeitada e a última versão aceita foi mantida, o que ilustra a função da verificação de construção na política de aceitação. Na mesma execução, uma das alterações aceitas removeu dois apontamentos, razão pela qual a condição A resolveu cinco apontamentos com quatro alterações aceitas. Somadas as duas repetições, foram 266 tentativas de correção: 199 aceitas, 64 rejeitadas (54 por respostas sem alteração de código e 10 por novos apontamentos), uma com falha de construção e duas interrompidas pelo limite de chamadas de classificação.

As decisões do filtro também se repetiram em grande parte. Na repetição 2, o filtro classificou 96 apontamentos, dos quais 34 como falsos positivos, contra 35 de 97 na repetição 1; no flask, foram 32 descartes em cada repetição, com predomínio de python:S6796. Os descartes de apontamentos que a condição A corrigiu repetiram-se no zustand (typescript:S3516) e no flask (python:S5747). Já o apontamento de java:S128 no jsoup, descartado na repetição 1, foi classificado como pertinente na repetição 2 e corrigido com aprovação nas verificações, o que mostra que a decisão do filtro para um mesmo apontamento pode variar entre execuções.

O custo da filtragem também se manteve. Na repetição 2, a condição B processou 3,80 milhões de tokens, contra 1,48 milhão na condição A (2,6 vezes), e teve duração ativa de 95,2 minutos, contra 90,9 minutos. Somadas as duas repetições, a condição B processou cerca de 2,5 vezes mais tokens e teve duração ativa 9% maior. Assim, a repetição 2 confirmou o padrão da repetição 1: a filtragem não alterou a quantidade de apontamentos resolvidos, reduziu as tentativas rejeitadas, de 38 para 26 nas duas repetições, e aumentou o custo de processamento.

## 4.9 DISCUSSÃO

Os resultados da repetição 1 não indicam diferença entre as condições na redução de apontamentos: a condição A resolveu 50 e a condição B, 49, com mediana zero das diferenças por repositório, e a repetição 2 repetiu esse padrão, com 52 e 49 apontamentos resolvidos. Nenhuma alteração aceita introduziu falha detectada pelas verificações funcionais; a única falha de construção da coleta, na repetição 2, foi barrada pela verificação antes da aceitação. Portanto, para a pergunta de pesquisa, nas condições examinadas, a filtragem não alterou de forma perceptível a redução de apontamentos nem a ocorrência de regressões detectadas. Esse resultado precisa ser lido com três ressalvas: a redução foi pequena em relação ao total inicial, porque o protocolo limitou cada execução a oito tentativas; foram realizadas apenas duas repetições por condição, que permitem observar a estabilidade do resultado, mas não estimar sua variabilidade com precisão; e a qualidade das decisões do filtro depende da classificação de referência pendente.

O efeito mais visível da filtragem foi sobre o encaminhamento das tentativas. No flask e no hackingtool, o filtro descartou apontamentos para os quais, na condição A, o modelo de correção não propôs alteração. Nesses casos, a condição B evitou tentativas sem resultado, mas não resolveu mais apontamentos, porque o orçamento restante foi aplicado a outros apontamentos ou, no flask, foi interrompido pelo esgotamento das classificações. Em outros três casos, o filtro descartou apontamentos que a condição A corrigiu com aprovação nas verificações. Se a classificação de referência confirmar que eram pertinentes, eles constituem descartes indevidos, o risco destacado por Wagner et al. (2025) ao transferir a filtragem para um novo domínio.

A proporção de falsos positivos atribuída pelo filtro variou conforme o projeto e a configuração da análise. Fora do flask, apenas 3 de 63 apontamentos classificados foram descartados. No flask, a maior parte dos descartes decorreu da combinação entre a versão do Python informada ao analisador e a versão mínima suportada pelo projeto. O caso mostra que um apontamento pode ser procedente para a configuração analisada e inadequado para o contexto do projeto. Ele também mostra que parte do que o filtro identificou poderia ser evitada pela configuração do analisador, o que reforça a necessidade de documentar as condições que produzem os indicadores, conforme a seção 2.2.

O comportamento do modelo de correção também funcionou como uma forma de filtragem implícita. Na condição A, sem classificação prévia, o modelo recusou alterações que quebrariam a interface pública das bibliotecas ou exigiriam uma versão de Python não suportada, com justificativas semelhantes às do filtro. Essas recusas consumiram tentativas, mas não introduziram alterações indevidas no código. A filtragem explícita antecipou parte dessas decisões, ao custo de cerca de 2,5 vezes mais tokens e de 9% mais tempo ativo, somadas as duas repetições. Esse custo foi maior do que o necessário no flask, porque os apontamentos descartados foram reclassificados a cada iteração. O registro da decisão por apontamento, reaproveitado entre iterações, é um ajuste indicado pela coleta.

A comparação entre regras indica que o desfecho dependeu mais da regra tratada do que da condição. Regras de mudança local, como duplicação de literais e declaração de variáveis, tiveram todas as tentativas aceitas, enquanto regras de nomenclatura em bibliotecas Java tiveram a maioria das tentativas rejeitadas. Como a fila é ordenada por severidade, as regras presentes nos primeiros apontamentos de cada projeto determinaram grande parte do resultado. Esse efeito aproxima os achados da observação de Borg, Ezzouhri e Tornhill (2024) sobre o uso isolado das saídas do SonarQube: a redução da contagem não expressa, sozinha, a utilidade das alterações, e uma recusa justificada pode ser preferível a uma mudança que remove o alerta e quebra clientes da biblioteca.

Em relação a Gonçalves (2025), os resultados confirmam a viabilidade de um ciclo de correção e reanálise com verificação automática, agora em três linguagens. A política de aceitação rejeitou dez propostas que introduziram novos apontamentos nas duas repetições, além de uma proposta que não compilava, o que mostra a utilidade da reanálise para impedir que um alerta seja trocado por outro. A baixa ocorrência de falhas de construção e de testes, uma em 266 tentativas, contudo, não permite afirmar equivalência funcional, porque a evidência se limita aos comportamentos cobertos pelos testes (SMITH et al., 2015). A inspeção técnica pendente é necessária para avaliar se as alterações aceitas e suas explicações correspondem ao que foi efetivamente modificado.

As principais ameaças à validade são a seleção intencional de nove repositórios, a limitação de oito tentativas por execução, o uso de um único modelo, a dependência da configuração do analisador e a possível presença dos projetos nos dados de treinamento do modelo. Também há variabilidade entre execuções: no JustAuth, a condição A teve quatro correções aceitas na repetição 1 e duas na repetição 2, e a condição B, uma e duas; no jsoup, a condição A passou de três para cinco apontamentos resolvidos. A classificação de referência e a inspeção por um único pesquisador permanecem como limitação reconhecida na metodologia.
