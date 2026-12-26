# Week 1 working agreement

Assignments are provisional. Keep actual contributions, approvals and attendance separate from plans. The application has no project-management pages.

## Review procedure

1. Start each change from an up-to-date develop branch after the foundation PR is approved. Keep main for releases.
2. Use Conventional Commits, small task branches and daily integration coordination. Link a PR to its task, test evidence and baseline commit. Record a real teammate review.
3. Require the verify job and peer approval before merging. Enable main protection in repository settings and record the effective rule. A documented rule alone cannot enforce it.
4. Apply PSR-12 and Laravel Pint, Vue style guidance, ESLint and Prettier. Use semantic HTML, accessible labels and responsive Bootstrap layouts with BEM for custom CSS. Current CI checks lint, build and tests. Formatting and W3C validation still require separate checks.
5. Never include credentials, private uploads or personal contact details in evidence. Test with generated accounts and synthetic examples.

## Planned daily checkpoints

| Day | Review topic | Evidence |
|---|---|---|
| 1 | Scope, roles, access and tools | Confirmed owners and real meeting notes |
| 2 | Data boundaries, authorization and relationships | Architecture and ERD comments |
| 3 | Screen inventory, user stories and response fields | Wireframes and OpenAPI draft |
| 4 | Branches, pull requests and CI | Settings evidence, peer review and checks |
| 5 | Rebuild from migrations and seeds, then demonstrate | MySQL output, Cypress test and approval record |

## Meeting record template

Create a dated copy for each actual meeting. Keep at least eight completed records across four weeks.

- Date, time, time zone and meeting channel
- Participants and chair
- Work demonstrated and linked commits
- Decisions and dissent
- Blockers and mitigation
- Action, owner, due date and next checkpoint

## Story examples

- Student: I need to retrieve my report after signing out. A new session can open the saved URL, while a different student gets 403.
- Technician: I need a priority queue. Only my assigned jobs appear and higher priorities come first.
- Administrator: I need to assign a report. The chosen technician belongs to the chosen department and the change appears once in history.

## Release evidence

Store the branch, commit, CI URL, relevant test name, expected and observed results, reviewer and date. Do not treat a sprint plan as evidence of execution. No coverage percentage may be reported without a coverage run.
