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
