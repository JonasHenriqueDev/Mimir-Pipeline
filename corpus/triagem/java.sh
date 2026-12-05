#!/bin/bash
cd "$(dirname "$0")"
M="-B -Dmaven.repo.local=/cache/m2"
S="mvn $M -q test -Dmaven.test.failure.ignore=true >/tmp/s.log 2>&1 || (tail -40 /tmp/s.log; exit 1)"
./triar.sh brettwooldridge/HikariCP maven:3.9-eclipse-temurin-11 "$S" "mvn $M -o test" &
./triar.sh justauth/JustAuth maven:3.9-eclipse-temurin-8 "$S" "mvn $M -o test" &
wait
./triar.sh pagehelper-org/Mybatis-PageHelper maven:3.9-eclipse-temurin-8 "$S" "mvn $M -o test" &
./triar.sh jhy/jsoup maven:3.9-eclipse-temurin-11 "$S" "mvn $M -o test" &
wait
./triar.sh TooTallNate/Java-WebSocket maven:3.9-eclipse-temurin-8 "$S" "mvn $M -o test" &
./triar.sh spring-projects/spring-petclinic maven:3.9-eclipse-temurin-17 "$S" "mvn $M -o test" &
wait
