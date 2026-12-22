Decisions behind this repo, dated where known, with reasons and owner requests. Read before changing naming, UI or design tokens, README structure, repo status or the library contract.

# Decisions

## Library (2026-11-25, `e938d17`)

- Compact syntax `& | ! ~`, groups and backslash escapes, compiled to a `query_string` string
  rather than an Elasticsearch client, so it works with Elasticsearch and OpenSearch and stays
  dependency-light (only `unicode-normalization`). MIT licence, MSRV 1.74.
- Operators are written in typed order with **no added precedence**. Users are told to
  parenthesise mixed `&`/`|`. Changing this would silently change existing searches.
- `precise` (quote every term) is the default. Raw mode lets wildcards and field names through.
- 2026-11-27 (PR #1, `docs/design-and-audit.md`): `filtered_by` parenthesises the filter (bug fix
  with a regression test). Nesting is capped at 128 for untrusted input.

## Inspection, atlas and Compiler Foundry (2026-11-27, PRs #2–#4)

- `Query::clauses()` exposes written structure only. It never infers Boolean precedence or
  executes a search.
- The reference page is static and offline. It shows a **finite set of specimens compiled by
  Rust** (`build_atlas`, checked in CI) and must not reimplement the parser in JavaScript.
  Arbitrary input goes through the CLI or the server.
- Identity: "Compiler Foundry", a blueprint/drafting theme (cobalt paper or dark ink), source →
  normalise → parse → compile rail, brand mark `[&]`. Cover and workflow images are real captures.
- Cross-repo design rules (themed-motion spec, 2026-11-27): one accent colour family, font weights
  400/600, spacing as 4px-multiple tokens, small radii and thin borders, no heavy shadows, glass,
  glows or purple-blue marketing gradients. Enforced by `docs/audit-styles.py`.

## Server, access and accounts (2026-11-27 – 2026-11-28, PRs #5–#7)

- The optional server wraps the unchanged library. Programmatic access goes through the shared
  access-kit snapshot (API keys, OAuth + PKCE, MCP) with a single read-only scope `queries:read`.
- First administrator: a dedicated `/first-login` page with no default account, allowed from
  loopback or with `ACCESS_SETUP_TOKEN` (PR #6).
- Registration: users asked for password and Google/GitHub sign-up with admin review. **Default
  closed** was an implementation decision announced to the owner. Applicants are always members,
  and accounts are never merged by e-mail (PR #7).
- The owner asked for nginx in front of the app in one Compose file (2026-11-28). nginx is the only
  public service and serves the static UI directly.

## Consolidation (2026-11-28, PR #8)

- Product-evolution design: Keyword Vault is the maintained product. The library, CLI and
  workbench were consolidated there (the library keeps its package name, API and MSRV, still
  version 0.1.0). This repo became a redirect/migration README plus a moved notice on the
  reference page, and the GitHub repo was **archived** (still public). History is kept.
- Release notes (2026-11-29): this repo stays archived and unchanged and gets no separate release.

## Polish round (2026-12-08)

- Server UI redesigned within the same tokens: navigation with `aria-current`, workbench grid,
  section index, badges, record rows with short visible text and a full `aria-label`, stat tiles,
  a usage chart hidden when there is no usage, empty states. It follows the system colour scheme;
  no manual toggle was added.
- Reference page: text at 13px or larger. It shares `--radius`, `--radius-lg`, `--sans` and
  `--mono` with the server CSS. The hatch/grid texture behind the schematic was removed, and a
  `.moved-notice` aside was added.
- The UI stays **English**. The "Compiler Foundry" name, cover and `cover.html` were left unchanged.
- README: a tour section with real screenshots of the server and reference page, plus "Run it locally".
  Moved to `docs/tour.md` on 2026-12-22, when the owner asked for short READMEs; the README now only redirects.
- Owner request: bilingual README as two files, `README.md` (English) and `README.zh_tw.md`
  (natural Taiwanese technical writing, not literal), with the same structure, screenshots and
  commands and a language switch line at the top. Keep them in sync.
- Capture and browser scripts honour `PLAYWRIGHT_CHROMIUM_PATH`, so a local Chromium is used
  instead of downloading browsers. Fixed ports are configurable by env var.
  `capture-server.py` was added for the server screenshots.
- Registration screenshots that the README does not reference are kept, because
  `registration_browser.py` regenerates them.

## Repo housekeeping (2026-12-08)

- Owner rule: no Rust incremental compilation on this machine (caches filled the disk).
  `.cargo/config.toml` sets `build.incremental = false`. Run `cargo clean` after a session.
- Claude Code context lives in `.claude/CLAUDE.md` and `.claude/context/`. Local settings and
  worktrees are git-ignored.
- No CHANGELOG has been introduced (none existed). Do not invent one without the owner.
- Owner-approved scrub (2026-12-08): the current files no longer name the private sibling
  projects or the customer. The shared themed-motion spec calls them 「私有儀表板 A／B／C」, and the
  access-kit docs were neutralised with `SNAPSHOT.json` regenerated, identically in all four public
  repos. Git history was deliberately not rewritten, so older commits still contain the names.
- Image re-capture (2026-12-08, after the owner noticed screenshots that did not match the new
  version):
  - Every capture script was re-run and its output diffed against the committed files.
  - Images that differed only in data, timestamps or sub-pixel noise were kept, to avoid binary churn.
  - Replaced: the motion clip, the Docker-only first-login screenshot and the dark first-login and
    registration images, which had caught a button mid-transition.
  - The browser tests now screenshot with transitions finished.
  - `capture-motion.py` records only the selection workflow.

## Password rule (2026-12-09, owner decision)

- Every password a person chooses is 8–200 characters, counted as characters: first-run setup,
  administrator-created accounts and self-registration. Self-registration was 12–256 before. The access-kit
  change came as one shared patch, identical in the four public repos, with `SNAPSHOT.json` regenerated.
  No other snapshot entries had drifted.
- One rule object in the UI (`PASSWORD_RULE` in `server/web/access.mjs`) drives the attributes, the hint
  "Use 8–200 characters." and the client-side message. The message is the same text as access-kit's
  server error.
- Sign-in keeps accepting up to 256 characters for accounts created under the old rule. The host's own
  zh-TW error strings for the same rule were left as they are (see the mixed-language gap).
