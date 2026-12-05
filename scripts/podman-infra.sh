#!/usr/bin/env bash
# Sobe SonarQube + PostgreSQL com Podman sem root (equivalente a infra/compose.yaml).
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
NET=mimir-pipeline-network
podman network exists $NET || podman network create $NET
podman volume create --ignore postgresql_data >/dev/null
for v in data extensions logs temp; do podman volume create --ignore sonarqube_$v >/dev/null; done
if ! podman container exists mimir-db; then
  podman run -d --name mimir-db --network $NET --network-alias db --restart unless-stopped \
    -e POSTGRES_USER=sonar -e POSTGRES_DB=sonar -e POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
    -v postgresql_data:/var/lib/postgresql/data \
    docker.io/library/postgres:17.11-bookworm
fi
podman start mimir-db >/dev/null
until podman exec mimir-db pg_isready -U sonar -d sonar >/dev/null 2>&1; do sleep 2; done
if ! podman container exists mimir-sonarqube; then
  podman run -d --name mimir-sonarqube --network $NET --network-alias sonarqube --restart unless-stopped \
    -e SONAR_JDBC_URL=jdbc:postgresql://db:5432/sonar -e SONAR_JDBC_USERNAME=sonar \
    -e SONAR_JDBC_PASSWORD="$POSTGRES_PASSWORD" -e SONAR_MULTI_QUALITY_MODE_ENABLED=false \
    -p 127.0.0.1:9000:9000 --ulimit nofile=131072:131072 --ulimit nproc=8192 \
    -v sonarqube_data:/opt/sonarqube/data -v sonarqube_extensions:/opt/sonarqube/extensions \
    -v sonarqube_logs:/opt/sonarqube/logs -v sonarqube_temp:/opt/sonarqube/temp \
    docker.io/library/sonarqube:26.9.0.129388-community
fi
podman start mimir-sonarqube >/dev/null
until curl -fsS http://localhost:9000/api/system/status 2>/dev/null | grep -q '"status":"UP"'; do sleep 5; done
echo "SonarQube UP"
