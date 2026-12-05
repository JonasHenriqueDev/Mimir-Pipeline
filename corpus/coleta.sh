#!/bin/bash
# Coleta principal: repetição 1 de todos os projetos, depois repetição 2; 2 execuções em paralelo.
# Retomável: pula configurações cujo log já registra "exit=0".
cd "$(dirname "$0")/.."
order="justauth nextchat agent-reach pagehelper zustand hackingtool jsoup lossless-cut flask"
list=""
for rep in 1 2; do for p in $order; do list="$list corpus/configs/$p-r$rep.yaml"; done; done
run_one() {
  cfg=$1; base=$(basename $cfg .yaml)
  if grep -qs "exit=0 $cfg" artifacts/logs/$base-*.log; then echo "já concluído: $cfg"; return; fi
  corpus/rodar.sh $cfg
}
export -f run_one
echo $list | tr ' ' '\n' | grep . | xargs -P 2 -I{} bash -c 'run_one {}'
