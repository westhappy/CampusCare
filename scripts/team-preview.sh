#!/usr/bin/env bash
# Isolated Codespaces rehearsal. Never changes GitHub port visibility.
set -euo pipefail
umask 077
[[ ${CODESPACES:-} == true && ${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-} == app.github.dev ]]
[[ ${CODESPACE_NAME:-} =~ ^[a-z0-9-]+$ ]]
cd "$(dirname "$0")/.."
host="$CODESPACE_NAME-8081.app.github.dev"
root="$HOME/.campuscare-team"
project=campuscare-team
stack(){ docker compose --env-file .env -p "$project" -f compose.yaml -f team.yaml "$@"; }
mode=${1:-check}
if [[ $mode == init ]]; then
  # Refuse to replace any files or attach volumes left from an earlier run.
  [[ -z $(docker volume ls -q --filter "label=com.docker.compose.project=$project") ]]
  mkdir -m 700 "$root"
  # Non-root container processes need to read tracked code, never the local secrets.
  git archive HEAD | (umask 022; tar -x -C "$root")
  git rev-parse HEAD > "$root/revision"
  cd "$root"
  sed -e "s|^APP_KEY=.*|APP_KEY=base64:$(openssl rand -base64 32)|" \
      -e "s/^DB_PASSWORD=.*/DB_PASSWORD=$(openssl rand -hex 24)/" \
      -e "s/^MYSQL_ROOT_PASSWORD=.*/MYSQL_ROOT_PASSWORD=$(openssl rand -hex 24)/" \
      -e 's/^APP_ENV=.*/APP_ENV=staging/' \
      -e "s|^APP_URL=.*|APP_URL=https://$host|" \
      -e "s/^SANCTUM_STATEFUL_DOMAINS=.*/SANCTUM_STATEFUL_DOMAINS=$host/" .env.example > .env
  printf '%s\n' SESSION_SECURE_COOKIE=true SESSION_HTTP_ONLY=true SESSION_SAME_SITE=lax >> .env
  cat > team.yaml <<'YAML'
services:
  web:
    ports: !override
      - "127.0.0.1:8081:80"
    volumes:
      - ./.env.gateway:/etc/nginx/conf.d/default.conf:ro
      - ./.env.access:/etc/nginx/team-access:ro
YAML
  sed -e '/^server {/a\    auth_basic "CampusCare team demo";\n    auth_basic_user_file /etc/nginx/team-access;\n    add_header X-Robots-Tag "noindex, nofollow" always;\n    add_header X-Frame-Options DENY always;\n    access_log off;' \
      -e 's/proxy_set_header Host $http_host;/proxy_set_header Host '"$host"';\n        proxy_set_header Authorization "";/' \
      -e '/include fastcgi_params;/a\        fastcgi_param HTTPS on;\n        fastcgi_param HTTP_HOST '"$host"';' \
      -e 's/fastcgi_param HTTP_AUTHORIZATION .*/fastcgi_param HTTP_AUTHORIZATION "";/' \
      docker/nginx.conf > .env.gateway
  # Only an irreversible verifier is mounted in nginx. Credentials stay outside the checkout.
  openssl rand -hex 18 > .env.pass
  printf 'team:%s\n' "$(openssl passwd -6 -stdin < .env.pass)" > .env.access
  # Parent directory is owner-only. Nginx workers read the mounted verifier.
  chmod 644 .env.access
  mode=start
fi
cd "$root"
grep -Fxq "APP_URL=https://$host" .env
grep -Fxq APP_DEBUG=false .env
grep -Fxq APP_ENV=staging .env
case "$mode" in
  start)
    stack config --quiet
    stack up -d --build --wait
    stack exec -T web nginx -t
    stack exec -T api php artisan migrate --force
    ;;
  stop) stack stop; exit ;;
  check) ;;
  *) echo 'Use init, start, check or stop.' >&2; exit 2 ;;
esac
base=http://127.0.0.1:8081
verify(){
  local expected=$1 path=$2 actual
  shift 2
  actual=$(curl --silent --show-error --max-time 10 --output /dev/null --write-out '%{http_code}' "$@" "$base$path")
  echo "$path -> $actual (expected $expected)"
  [[ $actual == "$expected" ]]
}
for path in / /up /api-docs/ /api/v1/me /sanctum/csrf-cookie /socket.io/; do verify 401 "$path"; done
verify 401 / -u team:wrong
with_gate(){ printf 'user = "team:%s"\n' "$(cat .env.pass)" | verify "$@" -K -; }
with_gate 200 /
with_gate 200 /up
with_gate 204 /sanctum/csrf-cookie
with_gate 401 /api/v1/me -H 'Accept: application/json'
stack ps --format '{{.Service}} {{.State}}'
echo "Team gateway verified locally. Keep 8081 private pending approval."
