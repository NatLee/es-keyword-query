Where the keyword syntax came from and which old behaviours the library keeps or deliberately changes. Read before changing syntax semantics, validation rules or error messages.

# Legacy origin

This repo is public. Describe the origin only by role, as below. Do not add company,
customer, product or internal project names, hostnames or sample data from the legacy
code. The committed README and docs do not mention the origin at all.

## How the origin was established

No design note or committed doc states the origin. It was established on 2026-12-08 by
comparing code read-only. The syntax comes from a small **Python query-preprocessing helper
class**. Near-identical copies of it lived in several internal projects:

- an internal keyword-management tool (Django REST backend, React frontend), where users stored
  keyword expressions;
- a social-listening search API and a command-line Elasticsearch export toolbox, which turned the
  expressions into searches;
- the backends of several internal analytics dashboards.

Evidence: the same operators and escapes, NFKC normalisation, default proximity distance 20,
the same comma-splitting and sub-query features, and the seven validation messages shared by
both versions. `Error::message_zh` reproduces those messages word for word. The copies differed
mainly in logging and in whether an invalid expression was refused (see below).

## Legacy behaviour (summarised, not copied)

- Constructor options: `precise` (default on), a comma separator for joining, an optional
  sub-query filter, and an allow-empty flag.
- Conversion: NFKC-normalise and trim, strip control characters U+0001–U+001A, swap escaped
  operators for placeholders, quote every run of non-operator characters when precise, then
  replace `&`/`|`/`!` with ` AND `/` OR `/` NOT ` by string substitution, and rewrite
  `"phrase" ~` / `~N` into `"phrase"~N` with regexes, using 20 when no number is given.
- Comma separator: split on *every* comma, wrap each part in parentheses and join with the
  separator (`OR` in the search API, where several `q` values were comma-joined).
- Sub-query: `<sub-query joined with AND> AND (<query>)`. The filter side was not parenthesised.
- Keyword list: remove parentheses, split on `&`, `|`, `!` and trim. `~` and escapes were not
  interpreted.
- Syntax check returned true/false and kept one message: empty input or empty parentheses,
  comma (only when asked), consecutive `*`, a repeated identical operator (`&&`), leading or
  trailing operator, lone `*`, unbalanced parentheses.
- Use: the keyword tool validated expressions on create, update, bulk import and in the admin
  form. Its "check keyword" endpoint returned a pass flag, the converted string and the message.
  The search API put the converted string into an Elasticsearch `query_string` filter with a
  caller-chosen field list, and used the keyword list for per-keyword features (inferred from
  parameter names).

Domain vocabulary: *keyword* / *keyword expression* (one saved boolean expression, often long
lists of brand or topic synonyms), *combination logic* (an expression built from other saved
keywords), *precise* (exact-phrase quoting), *near* / proximity (`~`), *sub-query* (filter),
*jump-off operator* (the legacy name for an escaped operator).

External systems, by role: an Elasticsearch cluster holding crawled social posts and news
articles, and the keyword tool's relational database holding saved expressions. The rewrite
talks to neither. It only produces strings, and the optional server stores accounts and
access data in its own SQLite file.

## Rules the rewrite keeps

NFKC + trim; control-character stripping; `precise` default on with double-quoted terms;
operators written in the order typed with no precedence added; bare `~` = slop 20; escaped
`\& \| \! \~` are literal; comma is literal by default, can be rejected, or can split and join
parenthesised parts; filter = `AND` around the query; the validation categories and their
Traditional Chinese messages. Keep those messages stable: they are the user-facing contract
inherited from the old tool.

## Deliberate changes (visible in code, tests and `docs/design-and-audit.md`)

- An invalid expression is always an `Error { kind, position }` and never produces output.
  Some legacy copies ran the check and still converted invalid input; the keyword tool's copy
  returned an empty string.
- Stricter checks: any two operators in a row (`a&|b`), missing operator (`(a)b`, `a ~ b`),
  misplaced or oversized proximity (`BadProximity`), nesting above 128 (`NestingTooDeep`).
- A real recursive parser replaced string substitution and regexes. Proximity is structural,
  and `\(`, `\)`, `\\` are also escapable.
- Under comma joining, a comma inside parentheses is an error. The legacy split also broke groups.
- `filtered_by` parenthesises the filter too, so an `OR` filter cannot leak into the query.
- `terms()` returns normalised, unescaped terms and proximity phrases without `~`.
- Not carried over: the allow-empty flag (empty is always an error), logging of expression
  contents (the server never logs query values), and search execution (field lists, date
  ranges, the Elasticsearch client).

## Old → new mapping

| Legacy | Rewrite |
|---|---|
| helper constructor + conversion | `Query::parse` / `parse_with`, `to_query_string()` |
| `precise` flag, default near distance 20 | `Options.precise`, `Options.default_slop` (server: `ES_SERVER_DEFAULT_SLOP`) |
| comma separator / comma check | `Comma::Join(Joiner)` / `Comma::Reject` |
| sub-query | `Query::filtered_by` |
| keyword list | `Query::terms()` |
| syntax check + message, "is format correct" helper | `validate()`, `Error::message_zh()` / `message()` with position |
| keyword tool's check endpoint | `examples/inspect.rs`, `/api/compiler/inspect`, `/api/v1/{compile_query,inspect_query,extract_terms}`, MCP tools |
| none | `Query::clauses()`, reference page, Compiler Foundry server, API keys / OAuth / MCP |

Keyword management itself (saving expressions, tags, history, comments, favourites, imports,
combinations of saved keywords, diffs) was never part of this crate. The maintained keyword
product is Keyword Vault, which also vendors this library.
