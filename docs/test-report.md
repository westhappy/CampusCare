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
