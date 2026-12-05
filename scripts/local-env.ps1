# Execute com: . .\scripts\local-env.ps1
# Importa somente variaveis conhecidas, sem executar o conteudo do arquivo.
$taskRoot = Split-Path -Parent $PSScriptRoot
$taskEnvFile = Join-Path $taskRoot '.env'
if (-not (Test-Path -LiteralPath $taskEnvFile)) { throw 'Arquivo .env nao encontrado.' }
foreach ($taskLine in Get-Content -LiteralPath $taskEnvFile) {
    if ($taskLine -match '^(SONAR_TOKEN|OLLAMA_API_KEY)=(.*)$') {
        [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2], 'Process')
    }
}
Write-Host 'Ambiente local carregado. Credenciais nao exibidas.'
