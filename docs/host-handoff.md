# External staging handoff

Use one authorized Linux host with Docker Compose, persistent database and upload volumes, and a DNS hostname with valid TLS. Keep the three application roles on a dedicated assessment installation. The Compose project runs six services on one host.

## Optional migration to a persistent host

1. Check for a school-provided Docker host. If no suitable host exists, check [Azure for Students](https://azure.microsoft.com/en-us/free/students/) using the student's own academic account. The offer and eligibility depend on account verification.
2. Check the actual subscription, remaining credit, spending protection, region and estimated cost for compute, public addressing, disk, backups and network traffic. Do not activate paid upgrades, paid DNS, marketplace images or an unrestricted subscription. If costs could reach personal funds, stop the rollout.
3. Set the presentation and assessment window. Keep enough credit to run through marking. A budget notification alone does not prevent spending. Plan when to stop and remove unused resources after verified backups and authorization.
4. Use the reviewed revision. Do not put private repository credentials, application keys or passwords in startup scripts, PDFs or screenshots. Give the runtime only the access it needs.

## Deployment and evidence

Follow the [staging guide](staging.md) with the approved host and its actual certificate. Keep the service private during initialization and use the [dedicated assessment bootstrap](installation.md). The gateway must support WebSockets. The database, relay, worker, Redis and PHP ports must remain private.

For a separate host serving Swagger UI, after the host is approved for access, run `bash scripts/verify-host.sh your-approved-hostname` from an independent network using the assigned DNS name. It checks the real certificate, application shell, health, API reference, guest rejection and cache policy. It does not authenticate or modify the site.

## Team demonstration on GitHub Codespaces

The original development instance uses private port 8080. The separate team installation runs on 8081 with its own database and upload storage. Never give the group the private account sheet. Only use fictional data. The team gateway deliberately returns 404 for /api-docs/. Open the local Swagger UI for the API demonstration.

1. Start the existing Codespace from the owner account. On the same development branch, run `bash scripts/team-preview.sh check`. If services are stopped, use `bash scripts/team-preview.sh start` and recheck. Do not repeat initialization or reseed the database.
2. In Ports, verify the intended visibility of both ports. Check the actual forwarded URL before sharing. A GitHub development warning may appear once. Verify the destination and use the website login.
3. Before presenting, check the URL from another network. Use three separate browser profiles. Run the [rehearsal](rehearsal.md) and record the browser, device, date, observed status and reviewer.
4. Return 8081 to private after the agreed access window. To pause only the team services run `bash scripts/team-preview.sh stop`. Stopping the entire Codespace interrupts both sites.

| Required evidence | Current status |
|---|---|
| Host and account spending protection | GitHub Codespaces. Zero paid overage budget checked at setup. Recheck availability before marking. |
| Public HTTPS URL and certificate | [Team login](https://crispy-enigma-r4549jwgp6x4h5vg6-8081.app.github.dev/) opened on 26 December 2026. Availability depends on the running Codespace. |
| Browser and device, network, date and reviewer | Awaiting real tests |
| Three accounts and separate confidential credential delivery | Three active roles confirmed in the team database. Share the appropriate credentials privately. |
| Cross-device status delivery, photo access and rating | Pending an independent device test |
| Backup location, restore owner and rollback revision | Confirm before release |

A transient Actions runner cannot supply the assessment URL. A private Codespace is suitable for the owner's rehearsal only.
