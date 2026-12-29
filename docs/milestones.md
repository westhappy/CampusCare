# CampusCare milestone checklist

Internal estimate based on the four weekly milestones in the project brief. Each week carries 25% for planning. Within a week, count only completed checks, with no partial credit. These are not assessment marks. Count each deliverable once. Recheck after any failing build. A passing development build does not establish production readiness.

## Week 1 · Foundation

- [x] Project plan, Gantt and provisional allocation
- [x] System architecture diagram
- [x] ERD and initial migrations
- [x] Core wireframes and [UI inventory](ui-inventory.md)
- [x] API draft, risks and initial test plan
- [x] Source repository, standards and CI
- [x] Docker Compose services
- [x] Laravel scaffolding
- [x] Vue, router and state scaffolding
- [ ] Actual kickoff minutes and team approval of plan, architecture and database

## Week 2 · Core development

- [x] Database relationships, migrations and repeatable seeds
- [x] Validated student registration
- [x] Sanctum login, logout and remember option
- [x] Role-based report access and account review
- [x] Profile editing with password check for email changes
- [x] Create text reports
- [x] Read authorized report details
- [x] Basic search and filters
- [x] Category and department lookup
- [x] Core SPA forms, lists, navigation and error states
- [x] CI build, lint, API and browser smoke tests
- [x] Account and report API contract for implemented endpoints
- [x] Reporter edits to own open reports
- [x] Admin soft deletion and audit trail
- [x] Photo validation, private storage, signed retrieval and upload UI
- [x] Category and department administration APIs
- [x] Comment API with access controls
- [x] Staff assignment and status write operations
- [ ] Full CRUD regression suite, reviewed integration and updated API contract
- [ ] Mid-project meeting and core demo record

## Week 3 · Integration

- [x] Advanced filtering, sorting and pagination
- [x] Status history retrieval and display
- [x] Live public comments, moderation and internal notes
- [x] WebSocket updates and two-client tests
- [x] Notification centre, unread counts, follows and queued delivery
- [x] Staff dashboard and repair workflow integration
- [x] Admin dashboard, charts, role management, SLA, settings and audit viewer
- [x] Resolution feedback and rating
- [x] Backup command, performance checks and integration suite
- [x] Swagger UI and documentation draft

## Week 4 · Release

- [x] Full assignment-to-feedback demo (three simultaneous HTTPS sessions)
- [x] Coverage, browser tests, defect fixes and test report
- [ ] Accessibility, cross-browser and responsive checks
- [x] Security and performance audit (code review and disposable CI measurements)
- [x] Staging host, HTTPS, Docker image build and deployment guide (temporary access verified on 26 December)
- [x] Backup and restore validation
- [x] Final technical manual, API reference and installation instructions
- [ ] Final report, meeting evidence, contributions and peer evaluations
- [ ] Reviewed release merge and Git evidence
- [ ] Slides, rehearsal and group presentation

## Evidence

[Account and reporting CI run](https://github.com/westhappy/CampusCare/actions/runs/51895856076) on 5422566. PHPUnit completed 14 tests and 115 assertions. Both Cypress scenarios passed using disposable MySQL. The account scenario exercised registration, administrator approval, sign-in, profile update and reload. The report scenario exercised submission and search after signing back in.

[Report CRUD and photo CI run](https://github.com/westhappy/CampusCare/actions/runs/51899408420) on 29a5d43. PHPUnit passed 17 tests and 150 assertions. The two Cypress scenarios passed with MySQL, including administrator deletion, student upload, image retrieval after sign-in and edit persistence. The first run returned 422 during multipart interception. Observing the response directly in the browser resolved the test failure with the application and validation rules unchanged. Full peer review and cross-browser testing remain pending.

[Repair workflow CI run](https://github.com/westhappy/CampusCare/actions/runs/51900727875) on 21d01ae. All 20 PHPUnit tests passed with 202 assertions. Three Cypress scenarios passed against disposable MySQL. The repair scenario submitted a new issue, managed a temporary department, switched between the reporter, administrator and technician, then checked the six status entries, student comment visibility, hidden internal notes and the closed editing restriction. The initial run attempted to type before comment loading finished. The revised UI exposes busy state and the scenario waits for readiness. Live delivery, peer review, branch integration and a real meeting record remain outstanding.

[Real-time CI run](https://github.com/westhappy/CampusCare/actions/runs/51902335311) on 252194d. All 21 PHPUnit tests and 226 assertions passed, together with three Cypress scenarios and a two-session Chrome test. The initial badge check reused an account with previous notifications. An isolated student account verified 0 → 1 → 2 → 3 → 0 across acknowledgement, comment, moderation and mark-all-read. The student document did not reload. The draft survived and the internal note stayed private. Two isolated browser sessions on one CI host do not establish performance on separate physical devices or a production network.

[Dashboard and rating CI](https://github.com/westhappy/CampusCare/actions/runs/51904220565) on 67f0fea validated role-specific charts, default settings, service target snapshots, audit access and a persisted student rating. The SLA fixture with two resolutions of 48 and 72 hours against a 48-hour target yielded a 60-hour mean and 50% compliance.

[Integration and recovery CI](https://github.com/westhappy/CampusCare/actions/runs/51924965018) on 01fd9bf passed 25 backend tests (296 assertions), three Cypress scenarios and a two-session live test. Chrome rendered all 37 documented operations. Public and internal reply audiences stayed separate. The Week 3 backup command created the dump and private archive. The distinct Week 4 restore drill imported the dump into an isolated MySQL instance, matched all 12 table counts and compared the private attachment byte for byte. No production data was used. The later staging check is recorded below.

[Responsive and staging CI](https://github.com/westhappy/CampusCare/actions/runs/51927085005) on d5667e8 passed all automated checks, including the contrast correction, 27 layout combinations, HTTPS and WSS. See the [test report](test-report.md) and [staging guide](staging.md). Manual browser and device acceptance remains open. The temporary runner provides no public submission URL.

[Security and performance CI](https://github.com/westhappy/CampusCare/actions/runs/51928659749) on 199e6aa passed 34 tests, 345 assertions, session revocation, CSRF and compression checks. The [review](security-review.md) covers ten risk categories. Manual security and device testing remains part of final acceptance. The [user guide](user-manual.md) has text for all three roles. The release notes below supersede this initial documentation status.

[Three-role verification](https://github.com/westhappy/CampusCare/actions/runs/51950212350) on a84b9a4 verified the complete workflow through saved feedback without reloading during the live sequence. The [rehearsal plan](rehearsal.md) is ready. The [private preview](private-preview.md) was subsequently started. Real device checks and the group presentation remain pending.


[Clean staging installation](https://github.com/westhappy/CampusCare/actions/runs/51952557916) on d2c16b0 passed the full workflow twice, including an empty database with no sample reports. Four dependency lockfiles are in source control. Project, technical and presentation PDFs are available in docs/submission. The [team handoff](host-handoff.md) distinguishes the public rehearsal from private development.

[Illustrated manual verification](https://github.com/westhappy/CampusCare/actions/runs/51993697419) captured four signed-in form views in a fresh test installation. The [technical guide](submission/CampusCare-Technical-Guide.pdf) includes these pages after the API reference. These are automated captures, separate from the outstanding device checks.

## Submission readiness

Foundation 9/10, core development 18/20, integration 10/10 and release 6/10. The equally weighted total is 850/1000. This counts completed items only. It excludes partial credit for a draft or automated coverage of a manual check. The course rubric is separate.

- Brief pp. 6–7. Collect the approved plan, at least eight genuine meeting records, contributions, individual peer evaluations, independent review and merge history. See the [evidence register](team-evidence.md).
- Brief pp. 7–8. Check the published branch against Laravel Pint, Prettier and HTML validation. Syntax checks and ESLint alone do not establish full formatting and markup compliance.
- Brief pp. 6–9. Test on separate devices, confirm photo access and live delivery on the submitted host, then rehearse the 15-minute demonstration and individual questions. Keep the test credentials out of submitted source and screenshots.
