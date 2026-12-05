## 4.2 EXECUÇÃO PILOTO E PARÂMETROS FIXADOS

A execução piloto utilizou o repositório Agent-Reach, com uma repetição de cada condição, e seus registros foram mantidos separados da coleta principal. O piloto cumpriu a finalidade prevista na seção 3.4.1 ao revelar dois problemas operacionais antes da coleta. O primeiro foi de permissão: o token de análise global do SonarQube permite enviar análises, mas não consultar os resultados pela interface de programação, o que interrompeu a primeira tentativa logo após a análise inicial; a coleta passou a usar um token de usuário.

O segundo problema afetou a validade das medições. Como todas as tentativas de uma execução são analisadas no mesmo projeto do SonarQube, inclusive as rejeitadas, a ferramenta reabriu apontamentos inalterados com chaves novas e, em um caso, reaproveitou a chave de um apontamento para outro literal da mesma linha. Além disso, mensagens que contêm contagens, como a quantidade de repetições de um literal, mudaram após correções em trechos vizinhos. Na primeira versão do piloto, quatro das oito tentativas da condição sem filtragem foram rejeitadas por supostos apontamentos novos, e a reanálise final divergiu da última versão aceita. O rastreamento foi então ajustado: a chave do servidor só é aceita quando regra, arquivo e mensagem normalizada coincidem com a identidade registrada; nos demais casos, a identidade é recuperada pelo conteúdo do apontamento, sem creditar como correção um alerta que permanece no código. Com o ajuste, as oito tentativas de cada condição foram validadas e aceitas, sem divergência na reanálise final.

Com o piloto, foram fixados os parâmetros do Quadro 4, iguais nas duas condições. O orçamento de correção é contado separadamente do orçamento de classificação, de modo que as duas condições dispõem do mesmo número máximo de tentativas de correção e os apontamentos descartados pelo filtro não consomem esse limite.

[QUADRO 4 – Parâmetros fixados para a coleta principal]
| Parâmetro | Valor |
|---|---|
| Analisador | SonarQube Community Build 26.9.0.129388, perfil padrão Sonar way, modo standard |
| Scanner | SonarScanner CLI 12.2.0.4256 |
| Modelo de linguagem | Claude Sonnet (claude-sonnet-5-5), acessado pelo Claude Code 2.1.337 em modo não interativo, sem ferramentas |
| Prompts | Versão 1.0.0, iguais nas duas condições; classificação apenas na condição B |
| Tentativas de correção por execução | Até 8 (até 2 por apontamento e até 3 iterações) |
| Chamadas de correção por execução | Até 12, incluindo retentativas |
| Chamadas de classificação por execução (B) | Até 60, em orçamento separado |
| Contexto enviado ao modelo | Até 40.000 caracteres por solicitação |
| Política de aceitação | Alvo removido, construção e testes aprovados e nenhum apontamento novo |
| Ambiente de verificação | Contêiner sem rede durante construção e testes |
| Repetições | 2 por condição, com ordem das condições sorteada |
Fonte: Elaboração própria (2026).

A ordem de escolha dos apontamentos segue a severidade e, em seguida, a regra e a localização. Por isso, as oito tentativas de uma execução tendem a se concentrar nas regras de maior severidade presentes no projeto. Essa característica decorre do protocolo e é considerada na interpretação dos resultados.
