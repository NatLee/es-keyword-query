English | [繁體中文](README.zh_tw.md)

![Keyword Vault — compiler and keyword collections](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/cover.png)

# es-keyword-query has moved to Keyword Vault

The maintained Rust library, CLI examples, compiler workbench and Traditional Chinese segmentation preview now live in **[NatLee/keyword-vault](https://github.com/NatLee/keyword-vault)**. This repository is retained as a read-only historical entry point. New issues and contributions belong in Keyword Vault.

The consolidation is released in [Keyword Vault PR #9](https://github.com/NatLee/keyword-vault/pull/9). The library keeps the `es-keyword-query` package name, `es_keyword_query` Rust module, compiler syntax and Rust 1.74 minimum. The full Vault service has its own newer toolchain requirements.

| Use | Maintained location |
|---|---|
| Rust library | [crates/es-keyword-query](https://github.com/NatLee/keyword-vault/tree/main/crates/es-keyword-query) |
| CLI and standalone inspection examples | [Compiler workbench guide](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-workbench.md) |
| Keyword collections, compiler and Chinese analysis UI | [Keyword Vault](https://github.com/NatLee/keyword-vault) |
| API, OAuth and MCP | [Current API and connection guide](https://github.com/NatLee/keyword-vault#account-connections-api-and-mcp) |
| Existing compiler service accounts | [Offline account migration](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md) |
| Migration and runtime verification | [Consolidation evidence](https://github.com/NatLee/keyword-vault/blob/main/docs/consolidation-verification.md) |

## A tour of the archived repository

The code in this repository still builds and runs for reproducibility. The screenshots below are captured from this revision with the scripts in `docs/` (`capture-server.py`, `capture-access.py`, `capture-reference.py`, `capture-workflow.py`) and the browser checks in `server/tests/`; all data in them is synthetic.

### Compiler workbench (optional server)

Write an expression with `&`, `|`, `!` and `~`, choose precise or raw mode and a default phrase slop, and read back the exact `query_string` the Rust compiler emits. Every clause is listed in written order with its joiner; selecting one shows its kind, join, exclusion and parent. Syntax errors are reported with the same structured message as the library.

![Compiler workbench with a compiled query_string and its clause list](docs/images/server-compiler.png)

The interface follows the system colour scheme and collapses to a single column on small screens.

| Dark | Mobile |
|---|---|
| ![Compiler workbench in the dark colour scheme](docs/images/server-compiler-dark.png) | <img src="docs/images/server-compiler-mobile.png" alt="Compiler workbench at 390 px" width="280" /> |

### Connections and access

One page holds everything about who may call the compiler: linked GitHub/Google identities, personal API keys, OAuth application grants, the usage and audit register and, for administrators, the registration policy, registration requests and history, registered applications and local accounts. A section index keeps the long page navigable.

![Connections page with linked identities and API keys](docs/images/server-connections.png)

API keys are shown once at creation; afterwards lists reveal only a prefix, scopes, audiences and expiry. The audit register counts actual API and MCP operations per day and lists each request with its outcome.

| API keys | Usage and audit |
|---|---|
| ![API key form and key list](docs/images/access-01.png) | ![Usage totals, daily chart and request table](docs/images/access-02.png) |

OAuth clients ask for consent on a fixed request: scopes, exact resource and expiry are displayed and cannot be edited in the form.

<img src="docs/images/access-03.png" alt="OAuth consent card listing the requested scopes, resource and expiry" width="520" />

<img src="docs/images/server-connections-mobile.png" alt="Connections page at 390 px in the dark colour scheme" width="280" />

### First administrator, sign-in and registration

A new installation has no default login. The first visit opens the administrator setup; afterwards the sign-in page offers the local password form, and GitHub/Google buttons stay disabled until their credentials are configured. Administrators choose whether registration is closed, needs approval or is open.

| First administrator | Sign in |
|---|---|
| ![First administrator setup](docs/images/first-login-light-1440.png) | ![Sign-in page with unconfigured providers disabled](docs/images/access-login-unconfigured.png) |

| Registration | Registration policy | Reviewing a request |
|---|---|---|
| ![Self-registration form](docs/images/registration-light-1440.png) | ![Registration policy choices](docs/images/registration-policy-light-1440.png) | ![Administrator review of a pending account](docs/images/registration-review-light-1440.png) |

### Offline reference page

`docs/index.html` is a static page that needs no server. It walks eight Rust-generated specimens through source, normalisation, structure and compiled output, lets you select any node of the parsed tree, add a second specimen as a filter, copy the query or export the inspection as JSON. It has a light/dark switch.

![Offline reference page in the dark theme](docs/images/reference-desktop.png)

| Light | Mobile |
|---|---|
| ![Offline reference page in the light theme](docs/images/reference-light.png) | <img src="docs/images/reference-mobile.png" alt="Offline reference page at 390 px" width="280" /> |

### Run it locally

```sh
# Library tests and the CLI inspector
cargo test
cargo run --example inspect -- '(tea|coffee)&shop!ad'

# Optional server with the web interface at http://127.0.0.1:8670
cargo run --manifest-path server/Cargo.toml
```

Run the server from the repository root so it finds `server/web`. `ES_SERVER_BIND`, `ES_SERVER_DATA_DIR` and `ACCESS_PUBLIC_URL` change the address, the SQLite directory and the public origin; `.env.example` lists the provider and setup-token variables. Open the address in a browser to create the first administrator, or run `es-keyword-query-server bootstrap <username>` with the password on standard input. For the reference page, open `docs/index.html` directly.

## Update a Rust dependency

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query" }
```

For reproducible builds, add the reviewed consolidated release revision:

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query", rev = "198ee523aa3a60d1313d03a6de65733971087a45" }
```

Imports stay the same:

```rust
use es_keyword_query::{Options, Query};
let query = Query::parse("(珍珠奶茶|(珍珠 鮮奶 ~))!廣告")?;
let compiled = query.to_query_string();
```

## Use the consolidated workbench

```sh
git clone https://github.com/NatLee/keyword-vault.git
cd keyword-vault
cargo run -p es-keyword-query --example inspect -- '茶&奶'
# Full application: nginx serves the UI and proxies the internal API.
docker compose up -d --build
```

Follow the [current first-administrator instructions](https://github.com/NatLee/keyword-vault#首次登入與建立管理員) for bootstrap; no default login is created. Chinese analysis previews use a pinned Traditional Chinese dictionary and show token offsets and dictionary fingerprints. Segmentation does not silently rewrite an existing query or install an Elasticsearch analyzer.

![Actual consolidated compiler workbench with Chinese analysis](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/consolidation-workbench-desktop-light.png)

## Existing service deployments

Read the complete [migration procedure](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md) before moving accounts. Stop both services, checkpoint SQLite normally, create a dry-run report and apply it with a new verified backup. The importer preserves disabled/review/password-login restrictions and rejects unsupported schemas or conflicting identities. It does not replace the destination database.

Old sessions, API keys, OAuth clients/grants and usage records are **not** imported. Users sign in again; administrators configure the new provider callback origin, register clients again and issue scoped credentials. Compatibility operations `compile_query`, `inspect_query` and `extract_terms` retain their payload and `compile_error` contract, but require an explicitly selected `queries:read` scope on the new origin.

The old source and history remain available for reproducibility. [Read the pre-consolidation README at its original revision](https://github.com/NatLee/es-keyword-query/blob/03e6a4da27e53f74012964c064b2179ef4f70113/README.md). Archived code receives no new fixes; follow the maintained repository for updates.
