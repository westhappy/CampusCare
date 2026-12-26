# CampusCare

Integration branch for an English campus maintenance portal. This branch targets PHP 8.3, Laravel 12, Sanctum, Vue 3, Router, Pinia, Axios, Bootstrap, MySQL 8.4, Nginx and Redis.

## First integration

Students can sign in, submit text reports and find previous reports in My reports. Staff see assigned work orders and administrators see all active records. The server owns reporter identity and initial status. Only the reporter, assigned technician and administrator may read an issue. The two migrations cover all twelve core tables plus Sanctum tokens. Upload, registration, dashboard, broadcast, assignment and feedback interfaces remain pending.

## Isolated development environment

Use a fresh development workspace with Docker Compose v2 and OpenSSL. Keep the web port private. Do not use real student details or production credentials. Start from the repository root. The following block refuses to overwrite an existing environment file.

~~~sh
(
  set -euC
  umask 077
  sed -e "s|^APP_KEY=.*|APP_KEY=base64:$(openssl rand -base64 32)|" \
      -e "s/^DB_PASSWORD=.*/DB_PASSWORD=$(openssl rand -hex 24)/" \
      -e "s/^MYSQL_ROOT_PASSWORD=.*/MYSQL_ROOT_PASSWORD=$(openssl rand -hex 24)/" .env.example > .env
)
~~~

Keep the generated .env private. Reuse it on subsequent starts. Run the following in the isolated environment.

~~~sh
docker compose up -d --build
docker compose exec api php artisan migrate
docker compose exec api php artisan db:seed
docker compose exec api php artisan campus:student demo@example.org
docker compose exec api vendor/bin/phpunit
~~~

Choose a local password when prompted. Use http://localhost:8080 on the development host. For private HTTPS forwarding, set APP_URL and SANCTUM_STATEFUL_DOMAINS to the forwarded origin and host respectively, then recreate the API service. Submit a report and reload the returned issue URL. Verify the saved location and Submitted status. Stop with docker compose stop to retain the database.

## Verification and review

See docs/openapi.yaml for the API contract. Feature tests use SQLite in memory. The CI smoke test uses disposable MySQL. The Redis worker is infrastructure only until notification jobs are implemented. Dependency lockfiles must be generated and reviewed before release. The development image contains test tools and is not a production deployment.

Follow CONTRIBUTING.md. Require a peer review and passing checks before merging into develop. Never commit secrets or real personal data.

## Week 1 review

- [Data model and deletion rules](docs/database.md)
- [API contract](docs/openapi.yaml)
- [Review procedure and meeting template](docs/working-agreement.md)

The demo seeder creates three sample roles, six issues and 21 history entries. Repeating it should leave those counts unchanged on a clean development database. The generated identities are fixtures, not shared login credentials.

## Tracking reports

Open My reports after signing back in. Search title or description and combine filters for location, category, status, priority and submission date (UTC). Results are paginated in groups of ten. Choose a title to see the status timeline. Browser Back restores the previous query. Dates in the timeline use the browser time zone. Search terms appear in the URL, so avoid entering personal details.

The CI browser test uses a disposable student and MySQL database to check persistence across sign-out, empty results, matching results and the detail timeline. Screenshots and video are disabled. API tests check ownership, assignment, administrative visibility, inactive accounts, soft deletion, pagination and invalid queries.
