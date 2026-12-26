# CampusCare security and performance review

## Scope

This review uses the [OWASP Top 10 (2025)](https://owasp.org/Top10/2025/) as a checklist for this repository. Evidence comes from source review, isolated PHP tests and the disposable Compose stack in CI. The review does not certify a public deployment. No external systems or real student data are used.

| Area | Control reviewed and evidence | Remaining action |
|---|---|---|
| A01 Access control | IssuePolicy scopes reading and editing. ListIssuesController restricts the base query by role. IssueController checks access before returning a signed photo. IssuePolicyTest covers owner, stranger, assigned staff, administration and inactive users. | Repeat the role walkthrough with the final accounts and host. |
| A02 Configuration | The staging override disables debug output, binds to loopback by default and requires an explicit hostname. Nginx denies other hosts. Sensitive API replies use private, no-store. | Check the actual firewall, debug setting, response headers and public routing before release. |
| A03 Supply chain | Builds use Composer, npm, Docker base images and CI extensions. Dependency ranges and moving tags mean builds can change. | Generate and review lockfiles with the target toolchain. Review dependency advisories and pin release images and CI dependencies before release. |
| A04 Data protection | Passwords use the Laravel hashed cast. TLS and secure session cookies are checked in a disposable browser. Photos remain in private storage. | Verify the public certificate chain, renewal and backup encryption off-host. |
| A05 Input handling | Report filters bind search values to fixed columns. Date input uses an explicit format. Vue interpolates report text as text. The staging policy restricts script sources. | Complete the course's manual input and browser rendering checks with fictional data. |
| A06 Design | Public signup is limited to pending students. Role changes require an administrator password and check active assignments. Queue messages contain recipient IDs rather than report text. | Confirm the approved escalation process and how long personal records should be retained. |
| A07 Authentication | Login regenerates the session. Login and registration are throttled. Disable and role changes advance a server-side session version and clear remembered login and API credentials. A restored account needs a fresh login. | Verify session expiry on independent devices. Review login limits for shared campus networks. |
| A08 Integrity | CI checks the API schema, migrations and recovery. Snapshot checksums detect accidental changes. | Restrict backup access, keep a separate integrity record, require peer review and record release digests. |
| A09 Logging | Audit entries record student review, repair changes and account roles. Event details use selected fields. | Define log retention, redact sensitive proxy data and configure alerts for repeated failures. |
| A10 Error handling | Transactions protect state transitions. Failed queue dispatch is reported after commit. Upload failures have cleanup handling. | Exercise host outages and monitor queue failures before wider use. |

## Changes from review

A previously authenticated device could miss the entire interval between disable and restore. Status alone could then appear valid again. Migration 000004 adds a monotonically increasing session version. Login records the version. Protected requests compare it with the account on the server. A stale device is signed out on its next protected request without rotating a different device's valid remember token. Data already rendered in an open tab cannot be recalled. Live signals carry no report content and a new ticket requires an authenticated request.

The Nginx staging policy restricts scripts and forms to the application origin, disallows framing, and allows the secure live connection. Inline styles remain enabled for UI compatibility. Attached photo previews can use blob URLs. The gateway applies a no-store rule to API and Sanctum responses and permits long-lived caching only for the fingerprinted asset path. The Swagger bundle and static assets use compression. Dynamic authenticated responses are excluded from this compression change.

Report date filtering compares created_at with two UTC bounds instead of applying a function to the indexed column. This allows the database to consider a range scan. The leap-day fixture includes midnight and the final second and excludes both neighboring days. A production speedup cannot be inferred without representative data and query plans.

## Reproduction and sign-off

Run the feature branch workflow against disposable data. Review the PHP and browser results, staging health check, negative hostname check, gzip byte counts, secure sign-in, session revocation, CSRF rejection, live connection and separate restore drill. See [test results](test-report.md) and [staging steps](staging.md). Retain failed runs as part of the test history.

The review is complete when every row has been examined and observations recorded. Remediation, the instructor's manual checks, team sign-off and the external hosting check remain distinct release activities.
