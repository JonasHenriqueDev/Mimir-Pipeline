#!/bin/bash
# uso: corpus/rodar.sh config.yaml  — executa A e B em segundo plano com registro
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
export PATH=$HOME/.local/bin:$PATH
cfg=$1; log=artifacts/logs/$(basename $cfg .yaml)-$(date +%Y%m%d-%H%M%S).log
mkdir -p artifacts/logs
.venv/bin/mimir-pipeline experiment --config "$cfg" > "$log" 2>&1
echo "exit=$? $cfg" >> "$log"
