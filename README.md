# CampusCare

[![CampusCare CI](https://github.com/westhappy/CampusCare/actions/workflows/ci.yml/badge.svg?branch=feature%2Fresponsive-qa)](https://github.com/westhappy/CampusCare/actions/workflows/ci.yml?query=branch%3Afeature%2Fresponsive-qa)

Integration branch for an English campus maintenance portal. This branch targets PHP 8.3, Laravel 12, Sanctum, Vue 3, Router, Pinia, Axios, Bootstrap, MySQL 8.4, Nginx and Redis.

## Portal overview

Students can sign in, submit reports with an optional photo and find previous reports in My reports. Staff see assigned work orders and administrators see all active records. The server owns reporter identity and initial status. Only the reporter, assigned technician and administrator may read an issue. The four migrations cover all twelve core tables plus Sanctum tokens. Dashboard and feedback instructions appear below.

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
docker compose config --quiet
docker compose up -d --build
docker compose exec api php artisan migrate
docker compose exec api php artisan migrate:status
docker compose exec api php artisan db:seed
docker compose exec api php artisan campus:student demo@example.org
docker compose exec api vendor/bin/phpunit
~~~

Run the student creation command once per new email on a fresh local database. Choose a local password when prompted. For a three-role walkthrough, follow the [installation guide](docs/installation.md). Use http://localhost:8080 on the development host. For private HTTPS forwarding, set APP_URL and SANCTUM_STATEFUL_DOMAINS to the forwarded origin and host respectively, then recreate the API service. Submit a report and reload the returned issue URL. Verify the saved location and Submitted status. Stop with docker compose stop to retain the database.

## Verification and review

See docs/openapi.yaml for the API contract. Feature tests use SQLite in memory. The CI smoke test uses disposable MySQL. The Redis worker delivers live update signals after database commits. Composer and the three application npm manifests have lockfiles. Keep dependency updates in reviewed commits. The development image contains test tools and is not a production deployment.

Follow CONTRIBUTING.md. Require a peer review and passing checks before merging into develop. Never commit secrets or real personal data.

## Week 1 review

- [Data model and deletion rules](docs/database.md)
- [API contract](docs/openapi.yaml)
- [UI inventory](docs/ui-inventory.md)
- [Review procedure and meeting template](docs/working-agreement.md)

The demo seeder creates three sample roles, six issues and 21 history entries. Repeating it should leave those counts unchanged on a clean development database. The generated identities are fixtures, not shared login credentials.

## Tracking reports

Open My reports after signing back in. Search title or description and combine filters for location, category, status, priority and submission date (UTC). Results are paginated in groups of ten. Choose a title to see the status timeline. Browser Back restores the previous query. Dates in the timeline use the browser time zone. Search terms appear in the URL, so avoid entering personal details.

The CI browser test uses a disposable student and MySQL database to check persistence across sign-out, empty results, matching results and the detail timeline. Cypress screenshots and video are disabled. The fresh-install run captures four selected forms using fictional accounts. The [illustrated walkthrough](docs/submission/CampusCare-Illustrated-Guide.pdf) is included in the technical guide. After UI changes, refresh it from a passing CampusCare-Illustrated-Guide workflow artifact before rendering the PDFs. No sign-in fields or session files are captured. API tests check ownership, assignment, administrative visibility, inactive accounts, soft deletion, pagination and invalid queries.

## Student registration and review

On a local disposable instance, seed the database first. Run `docker compose exec api php artisan campus:demo-admin` and set a unique password for the local admin@example.invalid fixture. Never use the fixture in production.

1. Choose Create a student account. Pending accounts cannot sign in.
2. Sign in as the seeded administrator. Under Student accounts, check the pending email and confirm Approve. Review actions are audited. The Active and Disabled lists support disabling and restoring student access.
3. Sign out and sign in with the approved student credentials. Only select Remember me on a private device.
4. Open My profile. Students can choose a department and edit their name, phone and email. Changing email requires the current password. Staff membership is read-only. Approval does not verify ownership of the mailbox.

See [Milestone checklist](docs/milestones.md) for the internal team progress measure.

## Report changes and private photos

Attach one optional JPEG, PNG or WebP to a new report. The file limit is 5 MiB and each dimension is limited to 8192 pixels. Files are stored on the private local disk in the campus_uploads Docker volume. Keep this volume together with the database when backing up. The database stores generated file names. Opening a detail page issues a five-minute signed image link. A valid link still requires an authenticated account with access to that report. Reload the detail page to renew a link.

The original student can edit the seven report fields through In Progress. The photo stays in place. Resolved and Closed are read-only. The server checks the status under a row lock before writing. An administrator can confirm Delete report. This soft deletion hides the record and its photo without purging the stored file. The audit log records the actor, action, time and issue identifier. Edits log changed field names without copying free text.

## Repair workflow

Use the seeded admin and staff fixtures only in local development. Configure staff@example.invalid with `docker compose exec api php artisan campus:demo-admin --staff` and a separate password. Use the administrator command without the staff flag for admin@example.invalid. Do not use real credentials.

1. A student submits a report. In Conversation, add a public comment about room access.
2. The administrator opens Work orders and acknowledges the report. Choose Electrical Services and Demo Staff, then assign the technician.
3. The technician opens the assigned work order, selects Internal only for a private note, starts the repair and marks it resolved.
4. The administrator reviews the timeline and closes the report.
5. The student reopens My reports. The six states are visible. Staff-only comments and status notes are excluded. Refresh comments retrieves the latest messages. When Live updates on is visible, changes also arrive automatically.

Only the administrator can moderate comments. The confirmation removes the selected comment and records its identifier in the audit log. The Service directory controls department targets in hours and category defaults. Deactivate a category to hide it from new reports. Deleting a referenced category or department returns a conflict, including references from soft-deleted reports.

## Live updates and inbox

Run all Compose services, including worker, live and redis. Nginx forwards WebSocket upgrades on /socket.io/ for the same host. Keep Redis and the relay private. Browser sessions request a single-use 30-second ticket from Laravel. The relay consumes it in Redis and joins a server-selected account room. It never receives the session cookie. The client reconnects with a fresh ticket after a disconnect.

The application stores notifications in MySQL during the report transaction. After commit, a Laravel job publishes recipient IDs through Redis. Socket.IO emits a content-free change signal. The browser then requests authorized data, including the unread count. A missed signal is reconciled on reconnection or reload. If Redis is offline, the database remains the source of notification history. The live indicator describes the socket connection, not guaranteed delivery of each job.

New reporters and newly assigned technicians follow their report automatically. Unfollow stops optional comment alerts. New submissions still alert administrators, assignments alert technicians and core status updates alert the reporter. Internal comments never target students. The notification page supports individual and bulk read actions. A report which has been removed or is inaccessible has no clickable notification link.

The two-client CI check uses two independent Chrome sessions against disposable MySQL. It checks an incoming report, status, comment, unread count, preservation of an unsent draft, moderation and privacy without reloading the student document. This is a development check, not a public deployment.

## Dashboards, administration and ratings

Select Dashboard as a technician or administrator. The default period includes all submission dates. The 7, 30 and 90 day filters start at midnight UTC on the first day and include today. A technician sees assigned reports only. The administrator also sees totals by building and category. Select an open job from the eight highest-priority items to continue the repair. Within a priority level, the oldest report comes first.

Resolved includes closed reports. Repair time runs from submission to resolution in elapsed hours. The mean excludes records with missing or reversed timestamps. SLA compliance divides the number resolved within the saved department target by the number with a valid duration and target. A repair completed exactly at the deadline counts as on time. No eligible data displays a dash. Soft-deleted issues are excluded.

Under Administration, administrators can review the audit log, search other active accounts, change roles after password confirmation and set the cached default service target for new departments. The default starts at 48 hours. The directory form pre-fills this value. Existing department targets and assigned repairs are unaffected. A technician needs a department. Close a user's outstanding work before changing roles. Sign in again after a role change.

The original student can submit one rating from 1 to 5 and an optional comment after resolution or closure. The student, assigned technician and administrators can see the review on the report. Dashboard ratings use only actual responses.

## API, test evidence and recovery

See the [integration guide](docs/integration-guide.md) for the system diagram, role walkthrough, local Swagger UI, backup commands, recovery boundaries and timing methodology. Run the development stack to open the [read-only API reference](http://localhost:8080/api-docs/).

## Release documentation

- [User guide for students, repair staff and administrators](docs/user-manual.md)
- [Security and performance review](docs/security-review.md)
- [Verification results and manual checks](docs/test-report.md)
- [HTTPS staging and recovery](docs/staging.md)
- [Private cloud rehearsal setup](docs/private-preview.md)
- [15-minute demonstration plan](docs/rehearsal.md)

## Assessment materials

- [Project report](docs/submission/CampusCare-Project-Report.pdf)
- [Technical guide](docs/submission/CampusCare-Technical-Guide.pdf)
- [Presentation PDF](docs/submission/CampusCare-Presentation.pdf)
- [Presenter questions](docs/questions.md)
- [Team evidence register](docs/team-evidence.md)
- [External staging handoff](docs/host-handoff.md)

Build the review PDFs from the repository root with `python docs/render.py` followed by `python docs/projection.py`. Use Python with PyMuPDF, ReportLab, PyYAML and lxml, plus Pandoc and Graphviz on PATH. Rebuild after adding final evidence. The application does not depend on the PDF tools.

Run `python scripts/check-docs.py` to compare the documented methods and paths against the route declarations and check the PDFs and repository links. The [verification run for 341d8a5](https://github.com/westhappy/CampusCare/actions/runs/51999648549) covers seeded and empty databases. See the [results and scope](docs/test-report.md). The [installation guide](docs/installation.md) explains how to create assessment accounts without storing passwords in Git.
