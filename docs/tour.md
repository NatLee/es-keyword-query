English | [繁體中文](tour.zh_tw.md) · [Back to the README](../README.md)

# A tour of the archived repository

The code in this repository still builds and runs for reproducibility. The screenshots below are captured from this revision with the scripts in `docs/` (`capture-server.py`, `capture-access.py`, `capture-reference.py`, `capture-workflow.py`) and the browser checks in `server/tests/`; all data in them is synthetic.

## Compiler workbench (optional server)

Write an expression with `&`, `|`, `!` and `~`, choose precise or raw mode and a default phrase slop, and read back the exact `query_string` the Rust compiler emits. Every clause is listed in written order with its joiner; selecting one shows its kind, join, exclusion and parent. Syntax errors are reported with the same structured message as the library.

![Compiler workbench with a compiled query_string and its clause list](images/server-compiler.png)

The interface follows the system colour scheme and collapses to a single column on small screens.

| Dark | Mobile |
|---|---|
| ![Compiler workbench in the dark colour scheme](images/server-compiler-dark.png) | <img src="images/server-compiler-mobile.png" alt="Compiler workbench at 390 px" width="280" /> |

## Connections and access

One page holds everything about who may call the compiler: linked GitHub/Google identities, personal API keys, OAuth application grants, the usage and audit register and, for administrators, the registration policy, registration requests and history, registered applications and local accounts. A section index keeps the long page navigable.

![Connections page with linked identities and API keys](images/server-connections.png)

API keys are shown once at creation; afterwards lists reveal only a prefix, scopes, audiences and expiry. The audit register counts actual API and MCP operations per day and lists each request with its outcome.

| API keys | Usage and audit |
|---|---|
| ![API key form and key list](images/access-01.png) | ![Usage totals, daily chart and request table](images/access-02.png) |

OAuth clients ask for consent on a fixed request: scopes, exact resource and expiry are displayed and cannot be edited in the form.

<img src="images/access-03.png" alt="OAuth consent card listing the requested scopes, resource and expiry" width="520" />

<img src="images/server-connections-mobile.png" alt="Connections page at 390 px in the dark colour scheme" width="280" />

## First administrator, sign-in and registration

A new installation has no default login. The first visit opens the administrator setup; afterwards the sign-in page offers the local password form, and GitHub/Google buttons stay disabled until their credentials are configured. Administrators choose whether registration is closed, needs approval or is open.

| First administrator | Sign in |
|---|---|
| ![First administrator setup](images/first-login-light-1440.png) | ![Sign-in page with unconfigured providers disabled](images/access-login-unconfigured.png) |

| Registration | Registration policy | Reviewing a request |
|---|---|---|
| ![Self-registration form](images/registration-light-1440.png) | ![Registration policy choices](images/registration-policy-light-1440.png) | ![Administrator review of a pending account](images/registration-review-light-1440.png) |

## Offline reference page

`docs/index.html` is a static page that needs no server. It walks eight Rust-generated specimens through source, normalisation, structure and compiled output, lets you select any node of the parsed tree, add a second specimen as a filter, copy the query or export the inspection as JSON. It has a light/dark switch.

![Offline reference page in the dark theme](images/reference-desktop.png)

| Light | Mobile |
|---|---|
| ![Offline reference page in the light theme](images/reference-light.png) | <img src="images/reference-mobile.png" alt="Offline reference page at 390 px" width="280" /> |

## Run it locally

```sh
# Library tests and the CLI inspector
cargo test
cargo run --example inspect -- '(tea|coffee)&shop!ad'

# Optional server with the web interface at http://127.0.0.1:8670
cargo run --manifest-path server/Cargo.toml
```

Run the server from the repository root so it finds `server/web`. `ES_SERVER_BIND`, `ES_SERVER_DATA_DIR` and `ACCESS_PUBLIC_URL` change the address, the SQLite directory and the public origin; `.env.example` lists the provider and setup-token variables. Open the address in a browser to create the first administrator, or run `es-keyword-query-server bootstrap <username>` with the password on standard input. For the reference page, open `docs/index.html` directly.
