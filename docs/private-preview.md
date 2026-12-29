# Private cloud rehearsal

Use this optional path for an owner-only rehearsal. It is separate from the [external HTTPS staging guide](staging.md). A private forwarded port requires the owner's GitHub session. Do not submit its URL as an independently accessible instructor link.

## Cost and privacy

Check the personal account's remaining [included compute and storage](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) and enforce a zero paid-spend limit before creating a machine. Skip this option if the budget cannot be confirmed. Stopping the machine ends compute use. Retained storage can continue to count toward usage. Do not add payment details to run this project.

Use a dedicated clean Codespace on the reviewed branch with Docker Compose v2. The repository does not start a machine automatically. Keep port 8080 **Private** throughout. GitHub handles the external HTTPS connection while the application listens only on loopback. Forward only the browser port. Keep the database, Redis, worker and socket relay internal.

## Operator procedure

1. In the cloud terminal run `bash scripts/preview.sh check`. This renders disposable settings and verifies the expected upstream hostname. It does not contact GitHub, start Docker or create an account.
2. Run `bash scripts/preview.sh start`. The script checks the Codespaces environment, creates private settings if absent, starts the six services and runs migrations. It expects the standard app.github.dev forwarding domain. A passed local health check alone does not prove that browser forwarding works.
3. For manual onboarding run `bash scripts/preview.sh admin` once. For a dedicated demo use `bash scripts/preview.sh rehearsal` instead and skip step 4 account creation. Follow the hidden prompts for the selected mode. Only manual onboarding needs an administrator email. Check **Ports** and ensure 8080 is private. Open that port from the signed-in browser. See [GitHub port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace).
4. Create the department in **Service directory**. Register two test student accounts, approve both and convert one to staff under **Administration** → **Access roles**. Choose the department. No sample credentials are seeded in staging.
5. For multiple simultaneous profiles each must also have access through GitHub's private gateway. Confirm sign-in, the live indicator, one submitted report and a received update. Use the [rehearsal plan](rehearsal.md).
6. Run `bash scripts/preview.sh stop` and stop the Codespace separately in GitHub. Keep any required backups private. Deleting a Codespace can discard its local volumes.

The private preview does not use the direct TLS override. Never point the preview overlay at an internet-facing server or make its forwarding port public. Use the dedicated staging configuration for external access.
