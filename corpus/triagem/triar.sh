#!/bin/bash
# uso: triar.sh owner/repo imagem "setup" "teste"   (teste roda sem rede)
repo=$1; img=$2; setup=$3; test=$4
name=${repo//\//__}; dir=$HOME/Dev/corpus2/$name
mkdir -p $HOME/Dev/corpus2 logs
[ -d $dir ] || git clone -q https://github.com/$repo $dir
sha=$(git -C $dir rev-parse HEAD)
git -C $dir clean -qfdx; git -C $dir checkout -q .
common="--rm --security-opt label=disable --user 1000:1000 -e HOME=/tmp/home -e CI=true -v $dir:/w -w /w -v $HOME/Dev/cache:/cache -e npm_config_cache=/cache/npm -e PIP_CACHE_DIR=/cache/pip -e YARN_CACHE_FOLDER=/cache/yarn -e COREPACK_HOME=/cache/corepack -e COREPACK_ENABLE_DOWNLOAD_PROMPT=0"
t0=$(date +%s)
timeout 1200 docker run $common --network bridge $img bash -lc "$setup" > logs/$name.setup.log 2>&1; rs=$?
t1=$(date +%s)
rt=NA
if [ $rs = 0 ]; then timeout 1200 docker run $common --network none $img bash -lc "$test" > logs/$name.test.log 2>&1; rt=$?; fi
t2=$(date +%s)
echo -e "$repo\t$sha\t$img\tsetup_rc=$rs\ttest_rc=$rt\tsetup_s=$((t1-t0))\ttest_s=$((t2-t1))" | tee -a resultados.tsv
