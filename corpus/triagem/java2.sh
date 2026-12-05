#!/bin/bash
cd "$(dirname "$0")"
M="-B -Dmaven.repo.local=/cache/m2"
S="mvn $M -q test -Dmaven.test.failure.ignore=true >/tmp/s.log 2>&1 || (tail -40 /tmp/s.log; exit 1)"
./triar.sh cryptomator/cryptomator maven:3-eclipse-temurin-27 "$S" "mvn $M -o test"
