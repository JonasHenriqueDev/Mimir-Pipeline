# Protocolo da coleta principal (fixado em 05/12/2026, antes do exame dos resultados)

## Corpus

Nove repositórios, três por linguagem, selecionados na ordem da busca (estrelas, decrescente)
entre os aprovados nos critérios de `busca/registro_busca_triagem.xlsx`:

| Linguagem | Repositório | Commit |
|---|---|---|
| Java | justauth/JustAuth | 694bbf1b010d93404e3bfb4824d90e9ddfaebebb |
| Java | pagehelper-org/Mybatis-PageHelper | 319fc366e2d930bcb048a5c71967b34a2788a79e |
| Java | jhy/jsoup | d90d57521d931db7bf7ee464a4c0a1a9293db088 |
| TypeScript | ChatGPTNextWeb/NextChat | 1d3dc331512929a4b1d3e82354e72acce33b5c7a |
| TypeScript | pmndrs/zustand | e76346b36c1e29e4de747996748fda3b22cda6d9 |
| TypeScript | mifi/lossless-cut | a30b05393768002f52a14b02fa8da374471c25a0 |
| Python | Panniantong/Agent-Reach | 8d9ecc1f5521fe7d223cde782aaa4005695e2671 |
| Python | Z4nzu/hackingtool | c3a858990f1f772e5c59f10c51f1a7aeb888ef23 |
| Python | pallets/flask | 49943b5a94413a530761350f04e896f76e8d620e |

## Parâmetros (iguais nas condições A e B)

- SonarQube Community Build 26.9.0.129388, perfil padrão (Sonar way), modo standard;
  SonarScanner CLI 12.2.0.4256 (imagem fixada por digest).
- Modelo: Claude Sonnet (`claude-sonnet-5-5`), via Claude Code 2.1.337 em modo não interativo,
  sem ferramentas, sem MCP e sem configurações locais; prompts versionados `PROMPT_VERSION=1.0.0`.
- Até 8 tentativas de correção por execução (`max_attempts`), até 12 chamadas de correção
  (`max_calls`, inclui retentativas), 1 retentativa por chamada, até 2 tentativas por
  apontamento e até 3 iterações. A classificação (condição B) tem orçamento próprio de 60
  chamadas e não consome o orçamento de correção.
- Contexto máximo de 40.000 caracteres; propostas de até 20.000 caracteres e 3 arquivos.
- Rejeição de propostas que introduzam novos apontamentos de manutenibilidade.
- Build e testes em contêiner, sem rede; instalação de dependências com rede.
- Duas repetições por condição; a repetição 1 de todos os projetos precede a repetição 2.
  Ordem das condições sorteada com semente 20261205 + repetição.
- Pausas por limite de uso da assinatura são registradas (`paused_seconds`) e descontadas da
  duração ativa.

## Amostras para avaliação manual (tamanhos fixados antes dos resultados)

- Classificação de referência: por projeto, na repetição 1 da condição B, até 5 apontamentos
  descartados pelo filtro e até 5 mantidos (pertinentes ou inconclusivos), sorteados com
  semente 2026. Planilha cega (`sample-labels`); a decisão do filtro fica em arquivo-chave
  separado. Taxas que combinam estratos são ponderadas pela população de cada estrato.
- Inspeção técnica: por execução da repetição 1 (A e B), até 3 propostas com diff,
  estratificadas por regra, semente 2026 (`sample-inspection`).

## Análise

Descritiva e pareada por repositório (B − A). As repetições de um projeto são agregadas por
média antes da descrição entre projetos (média, desvio-padrão, mediana, mínimo e máximo).
Redução relativa = 100 × (N inicial − N final) / N inicial, quando N inicial > 0. Execuções
incompletas e pares excluídos são relatados com o motivo. Sem testes de significância.

## Piloto

Agent-Reach, uma repetição, em `artifacts/piloto*` (separado da coleta). O piloto revelou
instabilidade das chaves do SonarQube entre análises do mesmo projeto, corrigida no
rastreamento antes da coleta principal.
