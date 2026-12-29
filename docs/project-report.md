# CampusCare project report

## A repair that everyone can follow

A student finds a faulty reading light at the library entrance. The student knows where it is and when the problem started. The administrator needs to decide who should fix it. The technician needs access information and a way to report the result. CampusCare keeps those decisions on one report, with a history that each participant can check.

A student can describe the fault, attach a photo and follow the work without repeatedly asking for updates. An administrator assigns the technician and confirms closure. The technician can discuss a visit with the student and keep operational details in a separate internal note. The original reporter can rate the repair once.

## Scope and acceptance

A repair moves through Submitted, Acknowledged, Assigned, In Progress, Resolved and Closed. The browser application uses English throughout. The same API serves the student, technician and administrator views. Access depends on the signed-in account, its role and its relationship to the report.

The acceptance scenario uses a single synthetic repair. The administrator and technician must receive it at the appropriate stage. Public messages and status changes must arrive while the student keeps the report open. An internal note must remain private. The rating must survive a reload.

## Delivery status

The three-role scenario passed on two isolated HTTPS installations, including a fresh database without sample reports. The team staging login opened over HTTPS on 26 December 2026. Verify the live URL again on another network. Device checks, peer review and the group presentation remain open. See page 6 for the automated results and evidence needed for handover.

**Evidence.** [Three-role verification](https://github.com/westhappy/CampusCare/actions/runs/51999648549) and [test report](test-report.md).

# Four-week delivery plan

Each column represents five planned working days. The schedule records intended work periods. Meeting dates and actual contribution records require separate evidence.

| Workstream | Week 1 | Week 2 | Week 3 | Week 4 |
|---|---|---|---|---|
| Scope and wireframes | Active | | | |
| Architecture and containers | Active | | | |
| Schema and seed data | Active | Active | | |
| Vue forms and navigation | Active | Active | | |
| Authentication and CRUD | | Active | | |
| Assignment and analytics | | Active | Active | |
| Live updates and feedback | | | Active | |
| Tests and API documentation | Active | Active | Active | Active |
| Security and deployment | | | | Active |
| Rehearsal and handover | | | | Active |

## Planned responsibilities

| Role | Work to coordinate | Handoff |
|---|---|---|
| Project manager and frontend lead | Schedule, interface and group demonstration | Confirm the workflow and acceptance criteria. |
| Technical lead | Architecture, access rules and deployment | Review API behavior and release checks. |
| Database and backend developer | Tables, queries, fixtures and repair history | Verify data constraints and restoration. |
| Frontend and API developer | Forms, navigation and real-time updates | Check validation and role-specific screens. |
| Full-stack, QA and DevOps | Automated checks, issue tracking and documentation | Record repeatable results and outstanding risks. |

These responsibilities describe the plan. The team must reconcile the final allocation with actual work before submission.

# User stories and acceptance criteria

| As a user, I want to… | Acceptance criterion | Evidence |
|---|---|---|
| Register as a student | A valid application remains pending until an administrator approves it. A student cannot choose an elevated role. | AccountTest and accounts.cy.js |
| Identify a repair location | A report saves the building, floor, room, category, priority and description. The server records the reporter. | ReportTest |
| Attach a photo privately | An authorized reader can retrieve the image. An unrelated student cannot. | ReportTest and report.cy.js |
| Correct an open report | The owner can edit an open report. Editing ends at resolution. Only an administrator can remove a report. | IssuePolicyTest and ReportTest |
| Find a previous report | Combined filters retain the role boundary. A date filter includes the whole specified UTC day. | ReportTest |
| Assign a technician | The administrator must select active staff in the chosen department. Invalid assignments cannot advance the report. | RepairTest |
| Discuss the visit | A reply keeps its parent's audience. Student views exclude internal notes. | RepairTest and repair.cy.js |
| Follow progress | The open student view receives status changes without losing an unsent comment. | two-clients.mjs and trio.mjs |
| Review service performance | Staff see their own work. Administrators see aggregate results and service target compliance. | DashboardTest |
| Rate a repair | The original reporter can rate a resolved or closed issue once. The review remains after reloading. | DashboardTest and trio.mjs |

## Definition of done

A feature needs a working interface, server-side checks and repeatable evidence. A release also needs review, an accessible installation and a demonstration with the intended audience. These decisions remain separate.

# Problems and resolutions

| Observation | Change | Verification |
|---|---|---|
| A photo upload returned 422 when the browser test intercepted the multipart request. | Observe the browser response without rewriting the image request. | [Upload and edit run](https://github.com/westhappy/CampusCare/actions/runs/51899408420) |
| A comment test typed while the conversation was still loading. | Expose the busy state and wait until the editor is ready. | [Repair run](https://github.com/westhappy/CampusCare/actions/runs/51900727875) |
| An account carried unread notifications from earlier tests. | Use an isolated reporter for the badge sequence. | [Two-client run](https://github.com/westhappy/CampusCare/actions/runs/51902335311) |
| The live connection indicator had insufficient contrast. | Darken both online and offline text while preserving the automated check. | [Browser run](https://github.com/westhappy/CampusCare/actions/runs/51927085005) |
| Suppressing all referrers interrupted sign-in. | Allow same-origin referrers so Sanctum can recognize requests from the application. | [Session run](https://github.com/westhappy/CampusCare/actions/runs/51928659749) |
| A restored account could retain an old device session. | Increase the account session version on disable and reject older sessions on the next protected request. | [Session run](https://github.com/westhappy/CampusCare/actions/runs/51928659749) |

## Risks before handover

- **Availability.** Test the actual URL on a second network before presenting. Keep an approved recovery plan if the host is unavailable.
- **Privacy.** Use fictional accounts and photos. Deliver temporary credentials separately and retire them after assessment.
- **Data loss.** Back up the database and private images together. Verify restoration in an isolated environment.
- **Collaboration.** Retain original reviews, minutes and contribution evidence. One repository account cannot establish who performed each task.

# Sprint retrospectives

These observations come from implementation and test records. Team members can add their own reflections when they review the report.

## Week 1 · Foundation

A repeatable development stack gave the team a common starting point. The initial plan separated database, interface and service work. A shared request and response example would have made the first integration easier to check. Confirm the original design decisions against the kickoff notes.

## Week 2 · Core workflows

Registration, account approval, report editing and private photos worked together in the browser. The first multipart test changed request behavior. Future upload tests should observe the real browser request and check the saved attachment in a new session. Keep the peer review and midpoint demonstration evidence with the merge request.

## Week 3 · Real-time integration

Separate browser sessions exposed the difference between an update arriving and the right person receiving it. Isolated fixtures made the unread count repeatable. Future real-time tests should always check the intended recipient, the excluded recipient and any unsent text.

## Week 4 · Release checks

The three-role run proved that all participants could follow the same issue. Browser testing also caught a login regression that backend tests missed. A clean installation and a real external network are different checks. The group should rehearse on the submitted host before presenting.

## Evidence still required from participants

The brief requires at least eight sets of genuine minutes, individual contributions and peer evaluations. The [team register](team-evidence.md) separates attendance, work products and approvals. No attendance, approval, contribution percentage or peer score is inferred from automated tests.

# What the release checks showed

## One repair, three independent sessions

In [run 51999648549](https://github.com/westhappy/CampusCare/actions/runs/51999648549), three Chrome sessions followed the same repair on revision **341d8a5**. The workflow passed with sample records and again after installation on an empty database.

| Participant | Action | Observed result |
|---|---|---|
| Student | Submitted a report, kept a comment draft open during an update and rated the repair. | The draft survived. The rating remained after reload. |
| Administrator | Acknowledged the report, selected a team and technician, then closed the repair. | The report history showed all six stages in order. |
| Technician | Started work, recorded an internal note and resolved the repair. | The student received the status change without seeing the note. |

## How to interpret the results

PHPUnit passed 34 tests with 353 assertions. The suite exercised 544 of 665 measured PHP statements (81.80%). Browser checks covered three pages at three widths in three browsers. These 27 combinations measure layout on a test runner. Physical devices and the forwarded site still need a separate check.

## Evidence needed for submission

- **Team records.** Attach at least eight dated meeting records, link each member's work to evidence and submit individual peer evaluations privately.
- **Code review.** Record an independent review, the checks on the reviewed revision and the approved merge.
- **Live demonstration.** Confirm the deployed revision, test from another network and rehearse the 15-minute presentation with all three roles. Deliver the test credentials privately.
