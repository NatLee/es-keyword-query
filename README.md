English | [繁體中文](README.zh_tw.md)

![Keyword Vault — compiler and keyword collections](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/cover.png)

# es-keyword-query has moved to Keyword Vault

This was a Rust library that turns boolean keyword expressions such as `(tea|coffee)&shop!ad` into an Elasticsearch `query_string`. It is now part of **[Keyword Vault](https://github.com/NatLee/keyword-vault)**, together with its CLI examples, the compiler workbench and a Traditional Chinese segmentation preview.

**This repository is archived.** It is kept as a read-only historical entry point and gets no more fixes. New issues and contributions belong in Keyword Vault.

## Where to go

| Use | Maintained location |
|---|---|
| Rust library | [crates/es-keyword-query](https://github.com/NatLee/keyword-vault/tree/main/crates/es-keyword-query) |
| CLI and standalone inspection examples | [Compiler workbench guide](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-workbench.md) |
| Keyword collections, compiler and Chinese analysis UI | [Keyword Vault](https://github.com/NatLee/keyword-vault) |
| API, OAuth and MCP | [Current API and connection guide](https://github.com/NatLee/keyword-vault/blob/main/docs/accounts.md) |
| Existing compiler service accounts | [Offline account migration](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md) |

## Update your dependency

Only the address changes. The package name, module, syntax and the Rust 1.74 minimum stay the same.

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query" }
```

## Documentation

| Document | What's in it |
|---|---|
| [Moving to Keyword Vault](docs/migration.md) | Pinning a revision, running the new workbench, moving an existing service |
| [A tour of the archived repository](docs/tour.md) | Screenshots of the last version, and how to run it locally |
| [The README before the move](https://github.com/NatLee/es-keyword-query/blob/03e6a4da27e53f74012964c064b2179ef4f70113/README.md) | The original documentation of the library |

The move is recorded in [Keyword Vault PR #9](https://github.com/NatLee/keyword-vault/pull/9), with its [migration and runtime checks](https://github.com/NatLee/keyword-vault/blob/main/docs/consolidation-verification.md).
