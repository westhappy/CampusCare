# CampusCare test report

## Scope and reproduction

Use the [verification workflow](../.github/workflows/ci.yml) in an isolated runner with Docker Compose, Node, Chrome, Firefox and Microsoft Edge. Every push to a feature branch runs with disposable credentials. Never run the cache resets or temporary credential setup against a shared environment. The SQLite suite resets its own schema. Browser flows use a separate MySQL database, a worker, Redis, Socket.IO and private file storage.

| Check | Expected result |
|---|---|
| PHP unit and feature tests | Reject unauthorized changes, validate input and persist authorized actions. Cover at least 70% of executable statements in app and routes. |
| Student account | Register, approve, sign in, update the profile and reload. |
| Reports | Upload a valid photo, retrieve it after signing in again, edit, filter and verify role restrictions. |
| Repair workflow | Assign staff, move through the status sequence, keep notes private and persist feedback. |
| Two Chrome sessions | Update the unread count without a reload, preserve a draft, keep internal notes private and clear the badge. |
| Responsive checks | Login, Report an issue and My reports fit 360 × 800, 768 × 1024 and 1440 × 900 without horizontal page overflow. |
| Keyboard and accessibility | Use Tab and Enter through the skip link and sign-in flow in each browser. Run axe WCAG 2.0 and 2.1 A/AA rules on the three screens in Chrome at each width. |
| Staging simulation | Verify the certificate, reject a mismatched host, sign in over HTTPS, check secure cookies, connect over WSS and sign out. |
| Recovery | Restore a separate database and compare table counts and private files. |

## Regression history

[Initial check](https://github.com/westhappy/CampusCare/actions/runs/51926800738) at 32771e0 passed 33 tests with 336 assertions and covered 521 of 588 PHP statements. The three Cypress scenarios, two-client check and Swagger rendering passed. The accessibility check detected low contrast on the small live status indicator on the report screen. The run stopped there. The follow-up darkened online and offline text against the navigation background and kept the same assertion.

## Verified result

[Follow-up run](https://github.com/westhappy/CampusCare/actions/runs/51927085005) on d5667e8 passed. All 33 PHP tests and 336 assertions passed. The measured PHP scope expanded with the staging command. PCOV reported 523 of 610 statements (85.74%), above the 70% gate.

- All three Cypress flows, the two-session live test and the Swagger check for 37 operations passed.
- Chrome 159.0.8154.58, Firefox 162.0.1 and Edge 159.0.4402.55 passed all 27 page and viewport combinations. Chrome reported no violations in the nine targeted axe scans. All three browsers completed keyboard sign-in.
- The staging gateway rejected a mismatched hostname. The bootstrap command refused to add a second administrator. Chrome completed HTTPS sign-in, secure cookie checks, WSS connection and sign-out. The isolated recovery drill matched 12 table counts and the attachment bytes.
- One runner measured a 415.7 ms Chrome navigation and ten dashboard requests with a 21.1 ms median and 32.0 ms maximum. These are loopback observations with test data.

## Manual checks awaiting evidence

Keep this checklist outside the application. Record the date, browser and OS versions, actual device, observed result, reviewer and issue reference for each pass or failure.

- On a phone, rotate the screen, open the keyboard, submit a report with a camera photo, and check for clipped text and obscured controls.
- On a tablet and desktop, inspect the student, staff and administrator views at normal and enlarged text sizes. Verify chart labels, long titles, pagination and feedback.
- In Chrome, Edge and Firefox, complete the repair flow using the keyboard, inspect visible focus and verify status announcements with a screen reader.
- From independent networks, check HTTPS, live updates, reconnect and private photo authorization on the submitted host.

Automated viewport checks do not establish physical-device usability. The axe checks cover a subset of accessibility requirements. PHP coverage excludes Vue and the Node relay. A complete security audit, sustained load test and group demonstration require separate evidence.

## Security and performance regression

[Run 51928185168](https://github.com/westhappy/CampusCare/actions/runs/51928185168) passed PHP tests but failed the student and administrator browser flows after sign-in. The gateway suppressed all referrers, including those Sanctum uses to identify same-origin browser reads. Restoring the same-origin referrer policy keeps cross-origin referrers disabled. The original browser assertions were retained.

[Run 51928659749](https://github.com/westhappy/CampusCare/actions/runs/51928659749) at 199e6aa passed all required steps. PHPUnit completed 34 tests and 345 assertions. The measured scope covered 531 of 619 PHP statements (85.78%). All three Cypress flows and all 27 layout combinations passed. The isolated recovery matched the 12 table counts and private attachment. Two additional audit records correspond to the disable and restore sequence.

| Measurement | Observed result | Method |
|---|---|---|
| Main JavaScript transfer | 262,717 bytes uncompressed and 106,343 bytes gzip, a 59.5% reduction | Same built asset fetched twice over TLS with different encoding preferences |
| Initial document | 403.8 ms | One Chrome navigation through load on the CI host |
| Dashboard over HTTP | Median 21.2 ms, maximum 37.6 ms | 10 sequential reads with JSON parsing |
| Dashboard over HTTPS | Median 19.9 ms, 95th percentile 25.4 ms | 20 sequential reads with JSON parsing, nearest rank |

The timing samples were collected separately on a small fixture set. They cannot establish a difference between protocols or predict public network latency. The transfer reduction applies to the main script only.

Chrome verified the secure session and live connection. A logout request lacking the CSRF header received 419. The authenticated profile response disallowed storage. In independent browser sessions an administrator disabled and restored an active student before the student's next profile request. That request returned 403, the next returned 401, and fresh credentials restored access. See the [security review](security-review.md) for remaining release checks.
