# es-keyword-query: working context

## What this is

A Rust library that compiles a short boolean keyword syntax (`a&b`, `a|b`, `a!b`,
`(a b ~5)`, groups, escapes) into an Elasticsearch / OpenSearch `query_string`.
It is for people who maintain long keyword lists (brand monitoring, media
tracking) and should not write Lucene by hand. Around it are an optional
standalone server named **Compiler Foundry** (axum + SQLite, plain static web UI,
API keys / OAuth / MCP) and an offline reference page.

**Status:** the maintained home is Keyword Vault (consolidation decided 2026-11-28).
This GitHub repo is public and **archived**: `gh repo view` reported
`isArchived: true` on 2026-12-08. The README is a short redirect; the tour and the migration steps are in
`docs/tour.md` and `docs/migration.md`. The owner has to unarchive the repo before anything can be pushed, so
check before you plan a PR.

## Layout

- `src/` library (`lib.rs` public API: `Query`, `Options`, `Comma`, `Clause`, `validate`; `parser.rs`; `error.rs` with English and Traditional Chinese messages). `tests/query.rs` integration tests.
- `examples/inspect.rs` CLI inspector (JSON). `examples/build_atlas.rs` writes `docs/atlas-data.js`.
- `server/` separate crate `es-keyword-query-server` with its own `Cargo.lock`: `src/` (routes, auth, config), `migrations/`, `web/` (static `index.html`, `access.css`, `access.mjs`, no build step), `tests/` (Rust + Playwright `*_browser.py`), `Dockerfile`, `Dockerfile.nginx`, `nginx.conf`.
- `crates/access-kit/` vendored snapshot of the shared access core (API keys, OAuth, MCP, registration). Do not hand-edit; `python3 crates/access-kit/scripts/snapshot.py --check` must pass.
- `docs/` offline reference page (`index.html`, `atlas.css`, `atlas.js`, generated `atlas-data.js`), capture and audit scripts (`*.py`), `images/` (screenshots, shown in `tour.md` / `tour.zh_tw.md`), `migration.md` / `migration.zh_tw.md`, verification notes, `superpowers/` (plans/specs from earlier rounds).
- `docker-compose.yml` + `.env.example`: nginx (public) in front of the API.

## Commands

```sh
# Library (repo root), same steps as CI
cargo fmt --check
cargo clippy --all-targets --locked -- -D warnings
cargo test --locked
cargo run --locked --example build_atlas -- --check   # drop --check to regenerate docs/atlas-data.js
cargo run --example inspect -- '(tea|coffee)&shop!ad'  # add --raw or --slop=N

# Server (from repo root, so ES_SERVER_STATIC_DIR's default server/web resolves)
cargo fmt --manifest-path server/Cargo.toml --check
cargo clippy --manifest-path server/Cargo.toml --all-targets --locked -- -D warnings
cargo test --manifest-path server/Cargo.toml --locked
cargo run --manifest-path server/Cargo.toml        # http://127.0.0.1:8670
cargo run --manifest-path server/Cargo.toml -- bootstrap <username>   # password on stdin

# Style audit (must print PASS)
python3 docs/audit-styles.py
```

- Server env: `ES_SERVER_BIND`, `ES_SERVER_DATA_DIR`, `ES_SERVER_DATABASE_PATH`,
  `ES_SERVER_STATIC_DIR`, `ES_SERVER_COOKIE_SECURE`, `ES_SERVER_DEFAULT_SLOP`,
  `ACCESS_PUBLIC_URL`, `ACCESS_SETUP_TOKEN`, `ACCESS_GITHUB_CLIENT_ID/SECRET`,
  `ACCESS_GOOGLE_CLIENT_ID/SECRET`, `ACCESS_DYNAMIC_CLIENT_REGISTRATION`. Compose adds `ES_PORT`.
  Use a scratch `ES_SERVER_DATA_DIR`; never commit `data/` or `*.db`.
- Browser tests and screenshots use Python Playwright. Set `PLAYWRIGHT_CHROMIUM_PATH`
  to a local Chromium; do not download browsers. Each script's env vars and
  prerequisites (running server, password file, test-support build, mock provider)
  are in [context/verification.md](context/verification.md).
- No dedicated smoke script exists. The closest are the server tests plus
  `server/tests/first_login_browser.py` (starts its own disposable server).

## Working rules

- Reply to the owner in Traditional Chinese (zh-TW).
- No secrets, real customer names or real data anywhere; demo data and screenshots
  use synthetic accounts and expressions. This repo is public: never name the
  company, customers or internal projects the syntax came from (see
  [context/legacy-origin.md](context/legacy-origin.md)).
- README is bilingual: `README.md` (English) and `README.zh_tw.md` (zh-TW), language
  switch line at the top of each. The same goes for `docs/tour*.md` and `docs/migration*.md`. Change both
  languages together, same structure, screenshots and commands.
- There is no CHANGELOG in this repo, so there is no `[Unreleased]` entry to add.
  Describe user-visible changes in the PR instead, or add a CHANGELOG first if the owner wants one.
- UI text is **English** here (server UI and reference page, `lang="en"`). That is
  the actual state, unlike the zh-TW UIs of the other rewrite repos. Do not translate
  it unasked. The library keeps both message sets (`Error::message`, `Error::message_zh`).
  The host's auth errors in `server/src/auth*.rs` are zh-TW strings, and the UI shows
  server `error` text as-is (see Known gaps).
- Do not weaken, skip or delete tests to get green.
- **Rust incremental compilation is off** (`.cargo/config.toml`, `[build] incremental = false`)
  because incremental caches under `target/` filled the disk. It covers the root crate,
  `server/` and `crates/access-kit`. Do not override it with `CARGO_INCREMENTAL=1`.
  **Run `cargo clean` when finished with a work session.** Building `server/` takes several GB.
- GitHub Actions on this account is blocked by a billing limit, so a red CI run there
  is not evidence of a code failure. Verify locally with the commands above.
- Do not commit, push or open PRs unless the owner asks.
- Library contract: emit operators in the order written, never add precedence, and keep
  quoting (`precise`), default slop 20, NFKC, escapes and error positions stable. The
  server and docs must use the library unchanged.
- Design rules, checked by `docs/audit-styles.py` and the browser tests: spacing in multiples
  of 4px (no %/rem/em/vw spacing), font weights 400/600 only, no box-shadow, blur or
  glass, one accent colour. Use the tokens in `server/web/access.css` (`--accent`,
  `--line`, `--radius`, `--sans`, `--mono` ...) rather than raw colours. The reference
  page shares `--radius`, `--radius-lg`, `--sans`, `--mono` and keeps text at 13px or larger.
- Password rule (owner decision 2026-12-09): 8–200 characters everywhere a password is chosen (setup,
  self-registration, admin-created accounts). In the UI it comes from `PASSWORD_RULE` in `server/web/access.mjs`.
  The vendored access-kit enforces it for registration, so change that only with the other three public repos.
- Fixed names: product/brand "Compiler Foundry" (mark `[&]`), crate `es-keyword-query`,
  server binary `es-keyword-query-server`, MCP/API scope `queries:read`, session cookie
  `es_session`, env prefixes `ES_SERVER_*` and `ACCESS_*`, default port 8670.
- Server UI follows the system colour scheme (no toggle). The reference page has its own
  light/dark toggle (default dark).

## Known gaps / not verified

- No Elasticsearch or OpenSearch cluster has ever been run against the output; only strings are tested.
- Every documentation image matches the current interface (re-checked 2026-12-08). The motion clip
  needs an ffmpeg shim, and the Docker-only first-login screenshot was reproduced without Docker. Both
  recipes are in [context/verification.md](context/verification.md).
- Docker itself (image build, `first_login_browser.py --docker`, the Compose/nginx path) and real
  GitHub/Google sign-in were not run in the latest rounds. Provider screens use the local mock provider.
- Mixed language: login, setup and password errors from `server/src/auth*.rs` are
  zh-TW, so they show up in Chinese inside the English UI. Compiler and access-kit errors
  are English. This was left as it is and the owner has not decided.
- 2026-12-08: names of the private sibling projects were removed from the current tree:
  `docs/superpowers/specs/2026-11-27-themed-motion-design.md` (now labelled 「私有儀表板 A／B／C」, private dashboards A/B/C)
  and the vendored `crates/access-kit` `INTERFACES.md` / `VERIFICATION.md` (`SNAPSHOT.json`
  regenerated; the four public copies are identical). Older git history still contains the names;
  it was deliberately not rewritten. Do not add such names back.
- MSRV 1.74 (library) and 1.88 (server) are declared but only the local stable toolchain was used.
- The 2026-12-08 polish, bilingual README and this context shipped in one squash-merged pull request. The GitHub
  repository was unarchived only for that merge and archived again afterwards; pushing anything else needs the owner
  to unarchive it first.

## Context records (read when relevant)

- [context/architecture.md](context/architecture.md): before changing the server, auth, storage, routes or config.
- [context/decisions.md](context/decisions.md): before changing naming, UI/design tokens, README structure or repo status.
- [context/verification.md](context/verification.md): before running tests, browser checks or re-capturing screenshots.
- [context/legacy-origin.md](context/legacy-origin.md): before changing syntax semantics or error rules, or when asked where the syntax came from.
