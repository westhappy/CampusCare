# External staging handoff

Use one authorized Linux host with Docker Compose, persistent database and upload volumes, and a DNS hostname with valid TLS. Keep the three application roles on a dedicated assessment installation. The Compose project runs six services on one host.

## Before allocating anything

1. Check for a school-provided Docker host. If no suitable host exists, check [Azure for Students](https://azure.microsoft.com/en-us/free/students/) using the student's own academic account. The offer and eligibility depend on account verification.
2. Check the actual subscription, remaining credit, spending protection, region and estimated cost for compute, public addressing, disk, backups and network traffic. Do not activate paid upgrades, paid DNS, marketplace images or an unrestricted subscription. If costs could reach personal funds, stop the rollout.
3. Set the presentation and assessment window. Keep enough credit to run through marking. A budget notification alone does not prevent spending. Plan when to stop and remove unused resources after verified backups and authorization.
4. Use the reviewed revision. Do not put private repository credentials, application keys or passwords in startup scripts, PDFs or screenshots. Give the runtime only the access it needs.

## Deployment and evidence

Follow the [staging guide](staging.md) with the approved host and its actual certificate. Keep the service private during initialization and use the [dedicated assessment bootstrap](installation.md). The gateway must support WebSockets. The database, relay, worker, Redis and PHP ports must remain private.

After the host is approved for access, run `bash scripts/verify-host.sh your-approved-hostname` from an independent network using the assigned DNS name. It checks the real certificate, application shell, health, API reference, guest rejection and cache policy. It does not authenticate or modify the site.

| Required evidence | Current status |
|---|---|
| Host and account spending protection | Awaiting verified provider access |
| Public HTTPS URL and certificate | Awaiting deployment |
| Browser and device, network, date and reviewer | Awaiting real tests |
| Three accounts and separate confidential credential delivery | Bootstrap prepared. No external accounts issued. |
| Cross-device status delivery, photo access and rating | Awaiting the deployed host |
| Backup location, restore owner and rollback revision | Confirm before release |

A transient Actions runner cannot supply the assessment URL. A private Codespace is suitable for the owner's rehearsal only.
