How this repo is verified: suites and last results, audits, browser checks, screenshot capture and tool quirks. Read before running checks or re-capturing README images.

# Verification

## Results as last run (2026-12-08, local, Rust 1.100 stable, macOS)

| Check | Result |
|---|---|
| root `cargo fmt --check`, `cargo clippy --all-targets --locked -- -D warnings` | pass |
| root `cargo test --locked` | 16 integration tests + 1 doctest pass |
| `cargo run --locked --example build_atlas -- --check` | pass (atlas data current) |
| `server/` fmt, clippy `-D warnings` | pass |
| `server/` `cargo test --locked` | 19 pass (unit, access, bootstrap CLI, first-login, registration) |
| `python3 docs/audit-styles.py` | PASS, 6 files scanned |
| `server/tests/first_login_browser.py`, `server/tests/registration_browser.py` | pass |
| `docs/verify-access-ledger.py` | 4 checks PASS |
| `python3 crates/access-kit/scripts/snapshot.py --check` | PASS |
| access-kit's own `cargo test --all-features` | not re-run; 27 passed on 2026-11-27 per `crates/access-kit/VERIFICATION.md` |

CI (`.github/workflows/ci.yml`) runs the root and `server/` fmt/clippy/test plus the atlas check.
GitHub Actions is blocked by the account's billing limit, so rely on local runs. Older command
logs are in `docs/verification/`. The per-feature notes are `docs/*-verification.md`.

Never verified: output against a real Elasticsearch/OpenSearch cluster, the declared MSRVs
(1.74 library, 1.88 server), real GitHub/Google sign-in, and in the latest round Docker
(`first_login_browser.py --docker`, Compose with nginx).

## Smoke test

There is no dedicated smoke script. The closest end-to-end check is the browser tests above: they
start a disposable server on loopback with a temporary database. For a manual smoke, run the
server with a scratch `ES_SERVER_DATA_DIR` and a free `ES_SERVER_BIND` port, create the first
admin on `/first-login` (or `bootstrap`), compile an expression on `/`, then open `/connections`.

## Browser tooling quirks

- Python Playwright is not a repo dependency. Use a venv that has it. Point every script at a
  local Chromium with `PLAYWRIGHT_CHROMIUM_PATH` (some scripts also accept `PLAYWRIGHT_CHANNEL`,
  e.g. `chrome`). Do not download browsers.
- Video (`docs/capture-motion.py` → `docs/images/feature-motion.webm`) needs Playwright's own
  ffmpeg build. The local cache had an older revision than Playwright expected, and a symlink
  workaround produced no video. A Homebrew `ffmpeg` exists on the machine; assembling the clip
  with it is untested. `capture-motion.py` also needs the repo served over HTTP (`ES_QA_URL`,
  e.g. `python3 -m http.server` on a free port).
- Run Python with `-B` or rely on the `__pycache__/` ignore rule. Building access-kit on its own
  creates an untracked `crates/access-kit/Cargo.lock`: delete it.
- A server build takes several GB in `server/target`. Do not create extra target dirs; the disk
  ran out once. Reuse `server/target` (e.g. `CARGO_TARGET_DIR=server/target` for the access-kit
  example) and `cargo clean` at the end.

## Screenshot capture (writes into `docs/images/`)

Scripts write images directly. Check the diff and keep the README image references in both
`README.md` and `README.zh_tw.md` valid. Use synthetic accounts (the scripts use a local user
named `demo`) and synthetic expressions only.

| Script | Needs | Env vars | Writes |
|---|---|---|---|
| `docs/capture-reference.py` | nothing (opens `docs/index.html`) | `PLAYWRIGHT_CHROMIUM_PATH`, `PLAYWRIGHT_CHANNEL` | `reference-desktop/light/mobile.png` |
| `docs/capture-workflow.py` | nothing, or the page over HTTP | `ES_QA_URL` (optional), Chromium vars | `workflow-01..03.png` |
| `docs/capture-server.py` | running server on loopback with local user `demo` | `SERVER_CAPTURE_URL` (default port 8670), `SERVER_CAPTURE_PASSWORD_FILE`, `PLAYWRIGHT_CHROMIUM_PATH` | `server-compiler{,-dark,-mobile}.png`, `server-connections{,-mobile}.png`, `access-login-unconfigured.png` (only when no provider is configured) |
| `docs/capture-access.py` | server built with `--features access-kit/test-support`, its `access_probe` example, the access-kit `mock_provider` example running; server started with `ACCESS_TEST_MOCK_PROVIDER_URL` and an exact `ACCESS_PUBLIC_URL` | `ACCESS_CAPTURE_URL`, `ACCESS_CAPTURE_PASSWORD_FILE`, `ACCESS_CAPTURE_CALLBACK_PORT`, `ACCESS_CAPTURE_PROBE` (path to `access_probe`), Chromium var | `access-01..03.png` |
| `docs/verify-access-ledger.py` | running server with user and usage | `ACCESS_LEDGER_URL`, `ACCESS_LEDGER_PASSWORD_FILE`, Chromium var | checks only |
| `server/tests/first_login_browser.py` | built server binary | `FIRST_LOGIN_BINARY`, `FIRST_LOGIN_PORT` (optional), Chromium var; flags `--entry-only`, `--docker` | `first-login-{light,dark}-{1440,390}.png` (`--docker`: `first-login-docker-token.png`) |
| `server/tests/registration_browser.py` | as above (reuses its server helper) | `FIRST_LOGIN_BINARY`, Chromium var | `registration-*.png` |
| `docs/capture-motion.py` | page over HTTP, working Playwright ffmpeg | `ES_QA_URL`, Chromium vars | `feature-motion.webm` |

Build commands for the access captures are in `docs/access-verification.md` and
`crates/access-kit/README.md`: the mock provider is run with
`cargo run --manifest-path crates/access-kit/Cargo.toml --features test-support --example mock_provider -- <loopback addr:port>`.
Stop every server and mock you started, and remove the scratch data dirs and password files.

Stale images as of 2026-12-08 (previous UI): `feature-motion.webm` (ffmpeg) and
`first-login-docker-token.png` (needs Docker).
