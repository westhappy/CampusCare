# Installation and test accounts

## Development installation

Use Docker Compose v2, OpenSSL and a clean, isolated checkout. Follow the [repository setup](../README.md) to generate a fresh application key and two independent database passwords. Keep the environment file private. Do not copy a developer database into staging.

1. Run `docker compose config --quiet` to validate the service definitions and `docker compose up --build -d` to start the stack.
2. Run `docker compose exec api php artisan migrate --force`. Check the four migrations with `docker compose exec api php artisan migrate:status`.
3. Only in local development, run `docker compose exec api php artisan db:seed`. This creates six sample reports and 21 history entries on a fresh database.
4. Create demo@example.org once with `docker compose exec api php artisan campus:student demo@example.org`. For the seeded admin@example.invalid and staff@example.invalid accounts, run `docker compose exec api php artisan campus:demo-admin` and repeat with `--staff`. Choose distinct passwords at the prompts.
5. Check the health response at `http://127.0.0.1:8080/up`. The interactive application is at the root. The read-only API guide is at `/api-docs/`.
6. Use `docker compose stop` to stop development services without deleting database and photo volumes.

## Team preview

[Open the team site](https://crispy-enigma-r4549jwgp6x4h5vg6-8081.app.github.dev/) while the Codespace is running. Port 8081 has its own database and existing accounts. Do not seed or initialize it again. Use [the handoff procedure](host-handoff.md) before presenting. Swagger UI is available locally only for this setup.

## Fresh demonstration installation

For a separate empty staging environment, complete the [TLS setup](staging.md) through migration. Choose one bootstrap method. For a single live administrator, use the administrator command in the staging guide. For a dedicated course demonstration, run `stage exec api php artisan campus:rehearsal` instead. On a private Codespace use `bash scripts/preview.sh rehearsal` after starting the stack.

| Role | Test identifier | First action |
|---|---|---|
| Student | student@example.invalid | Submit a report from the library. |
| Technician | staff@example.invalid | Watch Work orders for the new assignment. |
| Administrator | admin@example.invalid | Acknowledge and assign the repair to Demo Staff. |

Enter three different passwords of 16 to 72 bytes at the hidden prompts in student, technician and administrator order. The command requires staging and an empty user table. It creates Electrical Services and three active test users in one transaction. It does not reset existing passwords. The reserved addresses cannot receive mail.

Share credentials with the assessor through a private, approved channel only after the target host is verified. Do not include passwords in the report, slide deck, source, browser captures or CI output. Retire the demonstration environment after assessment.
