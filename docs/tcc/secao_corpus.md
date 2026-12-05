## 4.1 SELEÇÃO DOS REPOSITÓRIOS

A busca de repositórios foi executada em 5 de dezembro de 2026 por meio da interface de programação de busca do GitHub, com as três expressões apresentadas na seção 3.5.1, sem qualificadores adicionais. Os resultados foram ordenados pelo número de estrelas, em ordem decrescente, e foram examinados os 1.000 primeiros de cada linguagem, quantidade máxima devolvida por consulta. Na data da coleta, a plataforma informou 22.015.956 repositórios para Java, 20.238.182 para TypeScript e 36.843.119 para Python. Esses totais variam com o índice da plataforma e não constituem um quadro amostral completo; por isso, a seleção permanece intencional, conforme a seção 3.5, e não permite estimativas com margem de erro (PRODANOV; FREITAS, 2013, p. 98–99).

A triagem foi organizada em três etapas registradas para cada resultado. Na primeira, foram aplicados critérios de metadados: licença identificável, atualização a partir de 5 de dezembro de 2024 e tamanho de até 50 MB. Na segunda, a estrutura de arquivos de cada repositório foi examinada quanto à presença de manifesto de construção na raiz, à quantidade de arquivos de teste e de código-fonte e, para Java, à ausência de projetos Android e de módulos Maven múltiplos, que exigiriam ferramentas indisponíveis no ambiente ou configuração própria do analisador. Na terceira, os candidatos foram examinados na ordem da busca, com instalação das dependências em contêiner e execução da construção e dos testes sem acesso à rede, até a obtenção de três repositórios aprovados por linguagem. A Tabela 1 resume esse percurso.

[TABELA 1 – Resultados da busca e da triagem dos repositórios]
| Etapa | Java | TypeScript | Python |
|---|---|---|---|
| Resultados examinados | 1.000 | 1.000 | 1.000 |
| Excluídos por metadados | 738 | 618 | 599 |
| Excluídos pela estrutura do repositório | 239 | 283 | 210 |
| Elegíveis para execução | 23 | 99 | 191 |
| Examinados por execução até completar a amostra | 5 | 6 | 9 |
| Incluídos | 3 | 3 | 3 |
Fonte: Elaboração própria (2026).

O tamanho do repositório foi o motivo de exclusão mais frequente na etapa de metadados nas três linguagens (377 em Java, 533 em TypeScript e 446 em Python), seguido da ausência de licença identificável e da falta de atualização recente. Na etapa estrutural, predominaram a ausência de Maven na raiz e os projetos Maven com vários módulos, em Java; os monorrepositórios, em TypeScript; e a ausência de manifesto de instalação, em Python. Entre os resultados mais bem posicionados, muitos repositórios correspondem a listas de recursos, materiais de estudo ou sistemas de grande porte, o que explica a quantidade de exclusões antes da execução.

Na etapa de execução, onze candidatos foram excluídos com justificativa registrada. As causas foram a dependência de serviços ou recursos indisponíveis durante os testes, como Docker, navegadores, modelos de aprendizado de máquina e acesso à rede externa; falhas de construção; e suítes de teste com duração superior a 300 segundos, limite adotado porque a suíte é executada a cada tentativa de correção. O Quadro 3 apresenta os repositórios incluídos e os commits fixados.

[QUADRO 3 – Repositórios incluídos na coleta principal]
| Linguagem | Repositório | Posição na busca | Licença | Commit fixado |
|---|---|---|---|---|
| Java | justauth/JustAuth | 111 | MIT | 694bbf1b01 |
| Java | pagehelper-org/Mybatis-PageHelper | 192 | MIT | 319fc366e2 |
| Java | jhy/jsoup | 208 | MIT | d90d57521d |
| TypeScript | ChatGPTNextWeb/NextChat | 43 | MIT | 1d3dc33151 |
| TypeScript | pmndrs/zustand | 74 | MIT | e76346b36c |
| TypeScript | mifi/lossless-cut | 105 | GPL-2.0 | a30b053937 |
| Python | Panniantong/Agent-Reach | 29 | MIT | 8d9ecc1f55 |
| Python | Z4nzu/hackingtool | 55 | MIT | c3a858990f |
| Python | pallets/flask | 75 | BSD-3-Clause | 49943b5a94 |
Fonte: Elaboração própria (2026), com dados do GitHub.

O registro completo da busca, com os 3.000 resultados, os critérios e o motivo de cada exclusão, integra os artefatos da pesquisa, assim como os identificadores completos dos commits.
