[English](README.md) | 繁體中文

![Keyword Vault — 編譯器與關鍵字集合](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/cover.png)

# es-keyword-query 已搬遷至 Keyword Vault

這原本是一個 Rust 函式庫，把 `(tea|coffee)&shop!ad` 這類布林關鍵字運算式轉成 Elasticsearch 的 `query_string`。它現在是 **[Keyword Vault](https://github.com/NatLee/keyword-vault)** 的一部分，CLI 範例、編譯器工作台和繁體中文斷詞預覽也一起搬了過去。

**這個 repo 已經封存**，只保留作為唯讀的歷史入口，不會再有修正。新的 issue 與貢獻請改到 Keyword Vault。

## 該去哪裡

| 用途 | 目前維護位置 |
|---|---|
| Rust 函式庫 | [crates/es-keyword-query](https://github.com/NatLee/keyword-vault/tree/main/crates/es-keyword-query) |
| CLI 與獨立檢視範例 | [編譯器工作台指南](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-workbench.md) |
| 關鍵字集合、編譯器與中文分析介面 | [Keyword Vault](https://github.com/NatLee/keyword-vault) |
| API、OAuth 與 MCP | [現行 API 與連線指南](https://github.com/NatLee/keyword-vault/blob/main/docs/accounts.zh_tw.md) |
| 既有編譯器服務的帳號 | [離線帳號遷移](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md) |

## 更新相依套件

只有網址要改。套件名稱、模組、語法和最低版本 Rust 1.74 都不變。

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query" }
```

## 文件

| 文件 | 內容 |
|---|---|
| [搬到 Keyword Vault](docs/migration.zh_tw.md) | 固定 revision、執行新的工作台、搬移既有的服務 |
| [封存 repo 導覽](docs/tour.zh_tw.md) | 最後一版的畫面，以及怎麼在本機執行 |
| [搬遷前的 README](https://github.com/NatLee/es-keyword-query/blob/03e6a4da27e53f74012964c064b2179ef4f70113/README.md) | 函式庫原本的說明文件 |

整併內容記錄在 [Keyword Vault PR #9](https://github.com/NatLee/keyword-vault/pull/9)，另有[遷移與執行期驗證紀錄](https://github.com/NatLee/keyword-vault/blob/main/docs/consolidation-verification.md)。
