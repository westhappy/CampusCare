# CampusCare · Integration guide

This guide covers the development environment and evidence needed for release review. The [setup guide](../README.md) covers local boot, account creation, roles and service commands. The [data model](database.md) documents relationships. The [OpenAPI contract](openapi.yaml) describes request fields, response shapes and status codes.

## System boundary

```mermaid
flowchart TD
    Browser[Vue browser client] -->|HTTPS in staging| Gateway[Nginx]
    Gateway -->|REST| API[Laravel and Sanctum]
    Gateway -->|WebSocket| Relay[Socket.IO]
    Gateway -->|Static assets| Reference[Swagger UI]
    API -->|Transactions| Database[(MySQL)]
    API -->|Signed access| Files[(Private uploads)]
    API -->|Jobs and tickets| Broker[(Redis)]
    Broker --> Worker[Laravel worker]
    Worker -->|Publish recipient IDs| Broker
    Broker -->|Account signal| Relay
```

The local gateway uses HTTP on loopback. The [staging guide](staging.md) covers TLS, secure cookies and release checks. The API owns all access checks. An account signal tells the open browser to refresh authorized data. The socket payload contains no report text or photo. If a user loses access, a saved URL does not grant access.

Use Reply on an existing message to keep the conversation together. Replies retain the visibility of their parent. Each page shows up to 20 messages, with an excerpt for replies whose parent is on another page. Removing the original message leaves the remaining replies visible without its text.

## API reference

Start the Compose stack and open [Swagger UI](http://localhost:8080/api-docs/) on the development host. Filter by operation name, expand an endpoint, and review its parameters and response schema. The page loads a bundled copy of the contract and local Swagger UI assets. Request execution and remote validation are disabled. Keep the reference separate from the student interface. Rebuild the web image after editing the contract.

For a same-origin write, acquire the CSRF cookie, sign in and send the XSRF header. Use the API paths below relative to /api/v1. The role controls which records the server can return.

| Role | Demonstration | Acceptance evidence |
|---|---|---|
| Student | Register, await approval, sign in and submit a photo report | POST /issues returns 201. A fresh session retrieves the same report and image. |
| Administrator | Acknowledge, choose a department and assign an active technician | PATCH /issues/{id}/status advances exactly one step. Invalid assignments fail. |
| Technician | Open Dashboard, choose the job, add an internal note and resolve the repair | The assigned queue updates. The student sees the status and cannot read the note. |
| Student | Keep the report open as an administrator posts and removes a comment | The comment and unread count change without a document reload. The unsent draft survives. |
| Administrator | Close the resolved report, inspect the dashboard and audit log | The report counts once in the resolved group. The status history includes all six steps. |
| Student | Submit a rating and reload | The original review remains visible. Another submission returns 409. |

## Backup and recovery drill

Use a private, trusted machine with Bash, Docker Compose, gzip, tar, sha256sum, cmp, stat and OpenSSL. Keep space for both archives and a temporary MySQL instance. Pause application writes during capture so the database and private files represent the same point in time. The database dump uses a single transaction, but there is no atomic snapshot across the two storage systems.

Run from the repository root against a running development stack.

```bash
snapshot=$(bash scripts/backup.sh)
printf '%s\n' "$snapshot"
bash scripts/verify-backup.sh "$snapshot"
```

The backup command creates a fresh owner-only folder under backups. It writes database.sql.gz, uploads.tar.gz and a checksum manifest. Reject incomplete snapshots. The directory is excluded from Git and the Docker build context. It contains sensitive records and files. Encrypt it before transfer or long-term storage. The archive excludes application keys, environment credentials, sessions, Redis queues and source code. Protect configuration and recovery keys separately.

Only verify a trusted snapshot. The verifier checks the manifest, imports the SQL into a new MySQL 8.4 container with no external network, unpacks the photo archive in a private temporary directory and checks each referenced file size. Cleanup removes only those temporary verification resources. It never imports into the running source database. CI additionally compares counts for all twelve core tables and checks the restored photo bytes against the paused fixture data. Checksums can detect accidental damage but cannot establish that an untrusted archive is safe.

For an actual recovery, retain the original service and backup. Build an isolated replacement stack at the matching commit, provision fresh empty database and private file volumes, and validate the snapshot first. Import into the empty replacement only. Restore upload paths with the API service's ownership, verify migrations, logins, reports, history, photo access and queues, then obtain release approval before routing traffic. Do not use the disposable drill as a production cutover.

## Test and review notes

| Observation | Action | Remaining consideration |
|---|---|---|
| An upload returned 422 under multipart interception. | Observe the response from the browser without rewriting the file body. | Repeat with real phone camera files during device testing. |
| A test entered a comment while the form was disabled. | Wait for the visible ready state. | Exercise intermittent connections. |
| A shared test account already had unread records. | Create an isolated student for the two-client test. | Confirm reconnect behavior after real network loss. |
| Initial seeded departments did not expose the database default in memory. | Reload the department before copying the target onto sample repairs. | Historical targets before migration remain estimates. |

The CI navigation sample measures the first document through the browser load event. It excludes subsequent SPA interactions. Dashboard timing covers ten sequential authenticated fetches and JSON parsing in Chrome on the same runner. The median and maximum are development evidence. The fixture set is small and the measurement excludes public network latency, concurrent load and mobile hardware.

Before release, record actual meeting minutes and peer review, complete manual device checks and review the outstanding actions in the [security review](security-review.md), exercise a staging restore and verify deployment. Add role-specific screenshots to the final manual. No test run establishes the identity of contributors or constitutes team approval.

## Recorded integration run

[GitHub Actions 51924965018](https://github.com/westhappy/CampusCare/actions/runs/51924965018) used commit 01fd9bf and synthetic data. The suite completed 25 backend tests, 296 assertions, three Cypress scenarios and one two-session live scenario. Swagger UI displayed 37 operations. The initial document load took 246.9 ms. Ten sequential dashboard calls had a median of 20.3 ms and a maximum of 22.5 ms.

The recovery drill matched the source counts for users (6), issues (9), history entries (30), comments (7), attachments (1), feedback (2), bookmarks (5), notifications (16), audit records (13), categories (7), departments (1) and settings (1). The private photo passed a byte comparison. Counts alone cannot establish equality of every field. No production recovery was attempted.

## Three simultaneous roles

The staging drill runs frontend/trio.mjs after the TLS checks. It uses three independent Chrome sessions with student, staff and administrator views. It checks the same report URL, the order of all six history events, a private status note, public messages, draft retention, review delivery and review persistence. It compares the document start time for each session before deliberately reloading the student page. See the [rehearsal plan](rehearsal.md) for the in-person demonstration.
