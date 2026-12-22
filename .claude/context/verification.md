How this repo is verified: suites and last results, audits, browser checks, screenshot capture and tool quirks. Read before running checks or re-capturing the screenshots.

# Verification

## Results as last run (2026-12-08 and 2026-12-09, local, Rust 1.100 stable, macOS)

| Check | Result |
|---|---|
| root `cargo fmt --check`, `cargo clippy --all-targets --locked -- -D warnings` | pass |
| root `cargo test --locked` | 16 integration tests + 1 doctest pass |
| `cargo run --locked --example build_atlas -- --check` | pass (atlas data current) |
| `server/` fmt, clippy `-D warnings` | pass |
| `server/` `cargo test --locked` | 19 pass (unit, access, bootstrap CLI, first-login, registration) |
| `python3 docs/audit-styles.py` | PASS, 6 files scanned |
| `server/tests/first_login_browser.py`, `server/tests/registration_browser.py` | pass (2026-12-09; registration includes the 7/8-character password check) |
| `docs/verify-access-ledger.py` | 4 checks PASS |
| `python3 crates/access-kit/scripts/snapshot.py --check` | PASS |
| access-kit's own `cargo test --all-features` and clippy `--all-targets --all-features -D warnings` | 33 pass, clippy clean (2026-12-09; see the lockfile note below) |
| every capture script below, re-run 2026-12-08 against fresh demo instances | PASS; output diffed against the committed images (unchanged ones kept) |
| `first_login_browser.py`'s `docker_checks` against the native binary (see "Docker-only screenshot") | pass |

CI (`.github/workflows/ci.yml`) runs the root and `server/` fmt/clippy/test plus the atlas check.
CI does not run access-kit's own tests, and the crate has no lockfile. To run them, copy `server/Cargo.lock`
to `crates/access-kit/Cargo.lock`, run `CARGO_TARGET_DIR=server/target cargo test --manifest-path
crates/access-kit/Cargo.toml --all-features` without `--locked`, then delete the copied lockfile.
GitHub Actions is blocked by the account's billing limit, so rely on local runs. Older command
logs are in `docs/verification/`. The per-feature notes are `docs/*-verification.md`.

Never verified: output against a real Elasticsearch/OpenSearch cluster, the declared MSRVs
(1.74 library, 1.88 server), real GitHub/Google sign-in, and in the latest rounds Docker itself
(image build, `first_login_browser.py --docker`, Compose with nginx).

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
  ffmpeg build, which is not installed. Working shim (used 2026-12-08): make a scratch browsers
  directory, symlink the cached `chromium-<rev>` folder into it, add `ffmpeg-<rev>/ffmpeg-mac`
  linking to the Homebrew `ffmpeg` (the revision is the one Playwright's error names), and run
  with `PLAYWRIGHT_BROWSERS_PATH` pointing there. Never modify the real Playwright cache.
  `capture-motion.py` also needs the repo served over HTTP (`ES_QA_URL`, e.g.
  `python3 -m http.server --bind 127.0.0.1` on a free port). Extract a few frames with ffmpeg and
  look at them.
- Screenshot calls use `animations="disabled"`. Buttons have a 120 ms background transition, and
  without it a capture taken right after switching to the dark scheme shows the primary button
  half-way (blue with dark text). The dark first-login/registration images had this until 2026-12-08.
- `capture-server.py` writes `access-login-unconfigured.png` only when no provider is enabled. Run
  it first against an instance without providers, then against the mock-provider instance after
  `capture-access.py`, so the connections screenshots show linked identities.
- Run Python with `-B` or rely on the `__pycache__/` ignore rule. Building access-kit on its own
  creates an untracked `crates/access-kit/Cargo.lock`: delete it.
- A server build takes several GB in `server/target`. Do not create extra target dirs; the disk
  ran out once. Reuse `server/target` (e.g. `CARGO_TARGET_DIR=server/target` for the access-kit
  example) and `cargo clean` at the end.

## Screenshot capture (writes into `docs/images/`)

Scripts write images directly. Check the diff and keep the image references in both
`docs/tour.md` and `docs/tour.zh_tw.md` valid. Use synthetic accounts (the scripts use a local user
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
| `docs/capture-motion.py` | page over HTTP, Playwright's ffmpeg or the shim above | `ES_QA_URL`, `PLAYWRIGHT_BROWSERS_PATH` (shim), Chromium vars | `feature-motion.webm` |

Build commands for the access captures are in `docs/access-verification.md` and
`crates/access-kit/README.md`: the mock provider is run with
`cargo run --manifest-path crates/access-kit/Cargo.toml --features test-support --example mock_provider -- <loopback addr:port>`.
Stop every server and mock you started, and remove the scratch data dirs and password files.

### Docker-only screenshot without Docker

`first-login-docker-token.png` needs a non-loopback peer, which the container gets from Docker's
port publishing. Natively (2026-12-08): run the server binary with the container's environment
(temporary `ES_SERVER_DATA_DIR`, `ES_SERVER_STATIC_DIR=server/web`, `ACCESS_SETUP_TOKEN`,
`ACCESS_PUBLIC_URL` = the forwarder's origin) but bound to `127.0.0.1`. Put a small loopback TCP
forwarder in front whose upstream socket binds a non-loopback local address before connecting to
`127.0.0.1`. Then call `docker_checks` from `server/tests/first_login_browser.py` with its
`docker_server` replaced by that launcher. Nothing listens beyond loopback. The helper lived in the
session scratchpad and is not committed.

As of 2026-12-08 every documentation image and the motion clip match the current interface.
`docs/images/cover.png` is brand artwork rendered from `docs/images/src/cover.html`. It re-renders
byte-identically and depicts no UI screen.
