# Execution evidence

## Final QA run · 6 December 2026

| Run | Tested URL | Result |
|---|---|---|
| Domain tests | Node.js 24.22.3 | [14 passed, 0 failed](domain-results.txt) |
| Chromium 158.0.8127.0 · repository subpath | http://127.0.0.1:8080/closed-loop-marketing/ | [16 of 16 checkpoints passed](browser-results.txt) |
| Chromium 158.0.8127.0 · site root | http://127.0.0.1:8081/ | [16 of 16 checkpoints passed](browser-root-results.txt) |

The subpath run used the repository served as a child directory of a static HTTP server. It checked JavaScript MIME, same-origin resource URLs under the repository prefix, a rendition request, hash navigation, reload, persistence and reset. Hosting on the public GitHub Pages service remains pending approval. The test validates equivalent path behavior locally.

Key regression checks covered full withdrawal from months with existing tasks, revalidation after a task was added, first approval and v1 migration, preservation of actuals, and campaign lineage across version changes. The Base transfer still modeled ₹2,20,550 more attributed revenue at unchanged approved funds and actual spend.

## Reproduce

From the repository root, run the domain suite with Node.js 20 or newer.

```sh
npm test
```

Run a static server from the repository's parent directory with `python -m http.server 8080 --bind 127.0.0.1`. From the repository root in a second terminal, run:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py --url http://127.0.0.1:8080/closed-loop-marketing/ --screenshots docs/screenshots
```

Use a Python virtual environment for the test dependencies if needed. To use an installed Chromium binary, add `--chromium /absolute/path/to/chromium`. For a root run, start the server in the repository and point `--url` to that server's root. The runner uses an isolated browser session.

## Screenshot index

| Screenshot | Capture state |
|---|---|
| [Performance](screenshots/01-performance.png) | Initial launch actuals and CPA signal |
| [Planning](screenshots/02-planning.png) | New March budget approved with portfolio headroom visible |
| [Campaigns](screenshots/03-campaigns.png) | Funded retargeting campaign and assigned work |
| [Asset library](screenshots/04-assets.png) | Approved v2 with published usage and available renditions |
| [Published preview](screenshots/05-published.png) | Approved landing page after snapshot publication |
| [Mobile](screenshots/06-mobile.png) | Landing-page authoring on a 390 px viewport |
| [Approved transfer](screenshots/07-approved-transfer.png) | Audit register showing the ₹2 lakh March decision and rationale |

## Publication review

Reviewed the source, seed data, tests, documentation, PDF text, creatives and browser captures. The release contains synthetic business records and names, with Simron Meher identified as the portfolio candidate. Repository text scanning found no employer records, email addresses, credential patterns or private keys. The browser requested local project resources only. The materials distinguish independent prototype behavior from documented Adobe and Anaplan functionality and label the modeled financial result as illustrative. The source register records the unavailable official job description. The distribution ZIP excludes Git history, browser profiles, installed dependencies and test tooling binaries.
