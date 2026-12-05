# Ambiente local instalado

Ambiente preparado em 27/09/2026, em `C:\Dev\Mimir Pipeline`.

- Docker Desktop com contêineres Linux.
- SonarQube e PostgreSQL conforme os digests de `infra/compose.yaml`.
- SonarScanner conforme o digest de `configs/python.example.yaml`.
- Dependências Python sincronizadas com `uv.lock`.
- Ollama 0.34.4 e Qwen2.5-Coder 7B Q4_K_M.
- Modelo local `mimir-coder:7b-4k`: contexto de 4096 tokens, temperatura 0 e limite padrão de 512 tokens de saída. Receita em `configs/Modelfile.local`.

## Iniciar novamente

Abra Docker Desktop e Ollama. No PowerShell:

```powershell
Set-Location 'C:\Dev\Mimir Pipeline'
docker compose --env-file .env -f infra/compose.yaml up -d
. .\scripts\local-env.ps1
.\.venv\Scripts\mimir-pipeline.exe doctor --config configs/local-validation.yaml
```

O SonarQube está em http://localhost:9000, com usuário `admin`.
A senha gerada está em `SONAR_ADMIN_PASSWORD` no arquivo `.env`, junto do token do scanner e da senha do banco. Esse arquivo está excluído do Git. O valor `OLLAMA_API_KEY` é apenas um marcador exigido pelo cliente; a API local do Ollama não exige uma chave contratada.

## Verificar Scanner e classificação local

```powershell
.\.venv\Scripts\python.exe scripts/verify-local.py
```

Esse comando analisa uma fixture Python pequena com o Scanner real, classifica até três apontamentos pelo adaptador LLM do pipeline e salva respostas, consumo e duração em `artifacts/local-validation/check-.../`.

É uma verificação da instalação, não um resultado científico nem uma medida da acurácia do modelo. A fixture não integra os 30 repositórios. Ela precisa permanecer em `artifacts/local-validation/demo-sources/` para a configuração funcionar.

## Preparar os experimentos

Copie um exemplo de configuração e adapte repositório, commit, comandos e regras. A configuração local usa:

```yaml
llm:
  provider: openai_compatible
  base_url: http://127.0.0.1:11434/v1
  api_key_env: OLLAMA_API_KEY
  model: mimir-coder:7b-4k
  temperature: 0
  max_output_tokens: 512
  max_context_chars: 6000
  timeout_seconds: 600
  retries: 0
```

Os limites acima servem ao piloto de classificação. O contexto total também inclui instruções, regra e schema; confira truncamentos e ajuste o contexto no piloto. Propostas de correção podem exigir saídas maiores. O comando `experiment` executa filtragem e correção, não apenas classificação.

Para parar SonarQube e banco preservando os dados:

```powershell
docker compose --env-file .env -f infra/compose.yaml stop
```

Não remova volumes se precisar preservar análises e credenciais.
