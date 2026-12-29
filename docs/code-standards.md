# Source checks

Run from the repository root on a clean checkout. The quality job checks the application, automation and browser scenarios against the standards in Section 11 of the brief. It never formats the deployed site.

| Area | Check | Scope |
|---|---|---|
| PHP | Laravel Pint with PSR-12 and PHP syntax checks | Tracked PHP files and the artisan entry point |
| JavaScript and Vue | ESLint, Vue essential rules and unused variables | Vue source, tests, build configuration, live relay and API viewer script |
| Formatting | Prettier 3.5.3 with the root configuration | Tracked JS, MJS, Vue, CSS and HTML |
| HTML | Nu HTML Checker | Both HTML entry documents. Interactive states also require browser checks. |
| CSS | BEM names for shared workspace elements, form fields, dashboard and repair journey | Retain Bootstrap utilities and existing router state classes |
| Helpers | Bash syntax and Python compilation | Deployment, recovery, verification and PDF generation |

## Reproduce before review

Use a disposable checkout with the PHP dependencies installed, Java, npm and Node available. The workflow uses the API container for Pint.

```sh
npm --prefix frontend ci --ignore-scripts
git ls-files -z '*.php' artisan | xargs -0 vendor/bin/pint --preset psr12 --test
git ls-files -z '*.js' '*.mjs' '*.vue' '*.html' '*.css' | xargs -0 frontend/node_modules/.bin/prettier --check
frontend/node_modules/.bin/eslint --config frontend/eslint.config.js frontend/src frontend/*.mjs frontend/*.js frontend/cypress live/server.mjs docs/ui/init.js
```

To reproduce the HTML check, follow the pinned Nu validator command in [CI](../.github/workflows/ci.yml). For formatting changes, replace the Prettier check flag with `--write` or remove the Pint test flag in a working branch. Review the resulting diff and repeat the tests before requesting review.

The [isolated review](https://github.com/westhappy/CampusCare/actions/runs/51996858489) checked formatting before integration. Functional correctness, peer approval and manual acceptance are separate checks.
