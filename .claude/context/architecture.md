How the library, the optional server and the reference page fit together. Read before changing the parser contract, server routes, auth, storage or configuration.

# Architecture

## Library (`src/`)

- `Query::parse` / `parse_with(input, Options)` → `parser::parse`. Steps: NFKC-normalise,
  trim, drop control characters U+0001–U+001A, then parse recursively with a 128-level
  nesting limit (`ErrorKind::NestingTooDeep`).
- AST (crate-private): `Item { link: None|And|Or, negated, node }`, `Node::Term | Near{phrase, slop} | Group`.
- Output: `to_query_string()` writes operators in the order they were written (`AND`, `OR`,
  `NOT`) and adds no precedence. `precise` (default on) quotes every term.
  `default_slop` (default 20) applies to a bare `~`.
- `Comma`: `Literal` (default: a comma is part of the term), `Reject` (error), or
  `Join(And|Or)`: top-level commas split the input into parenthesised parts. A comma
  inside parentheses is an error.
- `filtered_by(filter)` → `(<filter>) AND (<query>)`. Both sides are parenthesised, so an
  `OR` filter cannot leak into the query.
- `terms()` lists terms and proximity phrases in the order written, excluded ones included.
  `clauses()` is a flat preorder view (parent index, kind, joiner, negated, text, slop,
  compiled output) used by the inspector, the atlas and the server.
- `Error { kind, position }`: the position is a character offset into the normalised, trimmed
  input. Messages come in English (`message`, `Display`) and Traditional Chinese (`message_zh`).
- Only runtime dependency: `unicode-normalization`. `serde_json` is dev-only (examples). MSRV 1.74.

## Optional server (`server/`, crate `es-keyword-query-server`, MSRV 1.88)

Request flow: axum router (`server/src/lib.rs`). `/api/*` host routes sit behind
`auth::origin_guard`: browser write requests must come from the same origin. Requests
without an `Origin` header (CLI) are allowed. All other paths are served from
`ES_SERVER_STATIC_DIR` with an `index.html` fallback. The access-kit router is merged in.
Body limit 1 MiB. Responses carry `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`
and `Referrer-Policy: same-origin`.

- Host routes: `/api/auth/{state,setup,login,logout,me,password}`, `/api/compiler/inspect`
  (cookie session), `/api/users` and `/api/users/{id}` (admin only).
- access-kit routes (merged): `/api/access/*` (overview, credentials = API keys, clients,
  grants, consents, identities, providers, usage, events), `/api/auth/register`,
  `/api/auth/registrations*` and `/api/auth/registration-events` (review), `/oauth/*`
  (authorize, token, revoke, register, consent, provider login/callback),
  `/.well-known/oauth-protected-resource` (and authorization-server metadata), `/mcp`, and the
  bearer API `/api/v1/{operation}` plus `/api/v1/openapi.json`.
- Domain operations (`server/src/access.rs`): `compile_query`, `inspect_query`, `extract_terms`.
  All are read-only, need scope `queries:read` and take `{expression, precise?, default_slop?}`.
  The account is re-checked as active before each run. Compilation is
  `server/src/compiler.rs` calling the library unchanged. Expressions are capped at 40,000 characters.
- Pages (static SPA in `server/web`): `/first-login`, `/login`, `/register`, `/` (compiler
  workbench), `/connections` (API keys, OAuth clients and grants, usage), `/consent`.
- CLI: `es-keyword-query-server bootstrap <username>` reads the password from stdin and calls the
  setup route in-process as loopback.

## Storage

SQLite via sqlx (WAL, foreign keys on, 8 connections). Migrations in `server/migrations` run on
start. The default file is `<ES_SERVER_DATA_DIR>/compiler-foundry.db` (`data/` by default).
- `0001_host.sql`: `users` (role `admin|member`, disabled), `sessions` (SHA-256 of the token only).
- `0002_access.sql`: identities (provider + subject), credentials (hashed API keys with scopes and
  audiences), OAuth clients, consents, codes, grants, tokens, provider flows, `access_events` and
  `access_daily` (usage ledger behind the connections charts).
- `0003`/`0004`: client registration, account `account_status`/`password_login_enabled`,
  registration policy (`closed|approval|open`), registrations and their review events.
- The access-kit migrations must stay byte-identical to the vendored snapshot. Add host changes as
  new numbered migrations and never edit applied ones.

## Auth and access model

- No default account. The first administrator is created on `/first-login` (or with `bootstrap`).
  It must come from a loopback peer, or present `ACCESS_SETUP_TOKEN` (32–512 characters, compared
  in constant time on SHA-256). Through nginx/Compose the peer is not loopback, so the token is needed.
- Passwords are hashed with argon2. The session cookie `es_session` is HttpOnly and SameSite=Lax,
  lasts 30 days and is `Secure` when the public URL is https or `ES_SERVER_COOKIE_SECURE` is set.
  After 5 failed logins an account is locked for 5 minutes (in memory).
- Password rule: 8–200 characters, counted as characters, for first-run setup, administrator-created
  accounts (`validate_password` in `server/src/auth.rs`) and self-registration (access-kit). Owner
  decision 2026-12-09. The UI takes min, max, hint and message from `PASSWORD_RULE` in
  `server/web/access.mjs`. Sign-in still accepts up to 256 characters, so accounts registered under the
  earlier 12–256 rule can sign in.
- Roles: `admin` and `member`. Registration defaults to closed. An admin can switch it to approval
  or open; new applicants are always members. GitHub/Google sign-in binds by provider + subject and
  never merges accounts by e-mail.
- Programmatic access: personal API keys and OAuth 2 Authorization Code + PKCE S256 with rotating
  refresh tokens and revocation. MCP is served at `/mcp` through rmcp. Dynamic client registration
  is off unless `ACCESS_DYNAMIC_CLIENT_REGISTRATION=true`.

## Configuration (names only)

`ES_SERVER_BIND` (default loopback port 8670), `ES_SERVER_DATA_DIR`, `ES_SERVER_DATABASE_PATH`,
`ES_SERVER_STATIC_DIR` (default `server/web`, relative to the working directory),
`ES_SERVER_COOKIE_SECURE`, `ES_SERVER_DEFAULT_SLOP`, `ACCESS_PUBLIC_URL` (the canonical origin,
also used for OAuth callbacks and the same-origin check), `ACCESS_SETUP_TOKEN`,
`ACCESS_GITHUB_CLIENT_ID/SECRET`, `ACCESS_GOOGLE_CLIENT_ID/SECRET`,
`ACCESS_DYNAMIC_CLIENT_REGISTRATION`, and `ACCESS_TEST_MOCK_PROVIDER_URL` (only compiled with the
`access-kit/test-support` feature, loopback only). Compose: `ES_PORT` (public nginx port).
Blank values count as unset.

## Deployment

`docker-compose.yml` has two services. `frontend` (nginx, `Dockerfile.nginx`, `nginx.conf`) is the
only published port: it serves `server/web` and proxies `/api`, `/oauth`, `/.well-known` and `/mcp`
to `api`, and answers `/healthz`. `api` (`server/Dockerfile`, a release build as a non-root user)
keeps its data on the `compiler-data` volume. The Dockerfile copies explicit paths only, so
`.cargo/`, `docs/` and `.claude/` are not in the image.

## Reference page (`docs/`)

Static and offline, with no JavaScript compiler. `atlas-data.js` holds a fixed set of specimens
compiled by Rust (`examples/build_atlas.rs`, checked in CI with `--check`). `atlas.js` renders the
specimens, the precise/raw switch, the clause tree and the filter composer. A `.moved-notice`
banner points to Keyword Vault.

## Invariants a change must not break

- Library output for the reference examples and tests: operator order kept, no added precedence,
  quoting, default slop 20, escapes `\& \| \! \~ \( \) \\`, NFKC, error kinds and positions.
- The server and docs never fork the compiler: they call the library, and `atlas-data.js` must
  match `build_atlas`.
- `crates/access-kit` is an immutable snapshot (`scripts/snapshot.py --check`).
- The server must never log tokens, cookies or query payloads. If logging is ever added, hard-filter
  `rmcp*` tracing targets as the access-kit README requires. No tracing subscriber is installed now
  (inferred from `server/src/main.rs`).
