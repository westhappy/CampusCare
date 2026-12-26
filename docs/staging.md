# CampusCare staging guide

Use a dedicated Docker host with persistent storage, Docker Compose v2.24.4 or later, an assigned hostname and a matching trusted TLS certificate. A provider or school subdomain is sufficient. The host must allow WebSocket upgrades. The GitHub Actions runner is temporary and cannot provide the hand-in URL.

## Initial setup

1. Use a clean checkout of the reviewed commit. Keep this host separate from development. Do not copy a demo database or run the sample seeder. Use a unique Compose project name for this environment.
2. Create a restricted .env from .env.example. Use APP_ENV=staging, APP_DEBUG=false and a new APP_KEY consisting of base64: followed by the result of openssl rand -base64 32. Generate separate DB_PASSWORD and MYSQL_ROOT_PASSWORD values with openssl rand -hex 32. Keep a protected backup of the key. Do not regenerate it on upgrades.
3. Set the following in .env. Replace the reserved example host. Use only a bare DNS hostname with no protocol, slash or port for CAMPUS_HOST. Place fullchain.pem and privkey.pem in a dedicated directory outside the checkout, with the private key readable only by the operator and Nginx master. Arrange renewal and reload before expiry.
   
       COMPOSE_PROJECT_NAME=campuscare-stage
       CAMPUS_HOST=campus.example.org
       CAMPUS_CERT_DIR=/srv/campuscare-certs
       CAMPUS_BIND=127.0.0.1
       APP_URL=https://campus.example.org
       SANCTUM_STATEFUL_DOMAINS=campus.example.org

4. Start privately. Keep port 443 blocked externally until initialization and review are complete. MySQL, Redis, PHP and the live relay have no published ports. The staging override removes the development mapping on 8080.

       stage() { docker compose -f compose.yaml -f compose.staging.yaml "$@"; }
       stage config --quiet
       stage up --build -d
       stage exec -T web nginx -t
       stage exec -T api php artisan migrate --force
       stage exec api php artisan campus:first-admin operator@example.org
       stage exec -T api php artisan migrate:status
       curl --resolve campus.example.org:443:127.0.0.1 -fsS https://campus.example.org/up

   For a dedicated demonstration, replace the first-admin command with the [three-role bootstrap](installation.md). Otherwise replace the email with the designated administrator. The command prompts for a password and refuses an existing administrator. No web registration can choose that role. Use separate fictional students and technicians for demonstrations. Confirm that categories and departments exist before testing assignments.

## Release checks

After approval, bind CAMPUS_BIND to the appropriate interface, apply the same Compose files again and allow only the intended audience through the firewall. Test the exact external HTTPS address on a second network, verify the certificate in a browser, and check registration, approval, photo upload and retrieval, notifications across two sessions, assignment, resolution and rating. Test sign-out and access restrictions. Record the URL, commit, date, audience and result. Check worker and live service logs for failed jobs without sharing credentials. Verify the URL again before the presentation.

## Maintenance and recovery

Use the same Compose project and both manifests for every deployment command. For the backup scripts export COMPOSE_FILE=compose.yaml:compose.staging.yaml on Linux. Pause writes, run bash scripts/backup.sh and verify the returned snapshot with bash scripts/verify-backup.sh followed by its path. Protect backups and store a copy off-host. Retain the previous image versions and schema details. If verification fails, keep traffic closed. Revert to the previous build only with a compatible schema. Otherwise restore the verified database and uploads into a separate clean environment, test and switch traffic after review. Never remove the active volumes during an upgrade.

After renewing the certificate files, run stage exec -T web nginx -t and stage exec -T web nginx -s reload. Recheck the certificate from outside the host.

## CI scope

The CI drill reuses disposable test records and an existing administrator to check refusal of a second bootstrap. It runs on 127.0.0.1 with an ephemeral test certificate. Curl checks that certificate directly and Chrome accepts only the additional generated public key for the smoke test. Public DNS, certificate renewal, a first administrator on a clean remote host and external connectivity still require the selected host.

## Upgrade for session revocation

Before switching an existing deployment, make a verified backup and pause requests and worker writes. Apply migration 000004 before accepting new traffic. Check the migration status, restart the application and worker on the same revision, and confirm a disabled then restored test account requires a fresh sign-in. Avoid rolling back the version counter while existing sessions remain valid. Verify no-store on authenticated API responses and gzip on the fingerprinted JavaScript asset separately.
