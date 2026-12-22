[English](migration.md) | 繁體中文 · [回到 README](../README.zh_tw.md)

# 搬到 Keyword Vault

函式庫沿用 `es-keyword-query` 套件名稱、`es_keyword_query` Rust 模組、編譯器語法，最低版本仍是 Rust 1.74；完整的 Vault 服務則另有較新的工具鏈需求。

## 更新 Rust 相依套件

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query" }
```

如果需要可重現的建置，請加上已審閱過的整併版 revision：

```toml
[dependencies]
es-keyword-query = { git = "https://github.com/NatLee/keyword-vault", package = "es-keyword-query", rev = "198ee523aa3a60d1313d03a6de65733971087a45" }
```

import 的寫法不變：

```rust
use es_keyword_query::{Options, Query};
let query = Query::parse("(珍珠奶茶|(珍珠 鮮奶 ~))!廣告")?;
let compiled = query.to_query_string();
```

## 使用整併後的工作台

```sh
git clone https://github.com/NatLee/keyword-vault.git
cd keyword-vault
cargo run -p es-keyword-query --example inspect -- '茶&奶'
# Full application: nginx serves the UI and proxies the internal API.
docker compose up -d --build
```

初始化請依照[目前的首位管理員建立說明](https://github.com/NatLee/keyword-vault/blob/main/docs/accounts.zh_tw.md#首次登入與建立管理員)操作；系統不會建立任何預設帳號。中文分析預覽使用固定版本的繁體中文詞典，並顯示 token 位移與詞典指紋。斷詞不會偷偷改寫既有的查詢，也不會替你安裝 Elasticsearch analyzer。

![整併後的編譯器工作台實際畫面，含中文分析](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/consolidation-workbench-desktop-light.png)

## 既有的服務部署

搬移帳號之前，請先讀完完整的[遷移流程](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md)。先停掉兩邊的服務，照正常程序對 SQLite 做 checkpoint，產生 dry-run 報告，再搭配一份新的、驗證過的備份實際套用。匯入工具會保留停用、待審核與密碼登入等限制，遇到不支援的 schema 或互相衝突的身分會直接拒絕，而且不會取代目的端的資料庫。

舊的 session、API 金鑰、OAuth 用戶端與授權、用量紀錄都**不會**匯入。使用者需要重新登入；管理員要設定新的供應商 callback origin、重新註冊用戶端，並核發帶有 scope 的憑證。相容操作 `compile_query`、`inspect_query` 與 `extract_terms` 的 payload 和 `compile_error` 契約維持不變，但在新的 origin 上必須明確選取 `queries:read` scope。

舊的原始碼與歷史紀錄仍然保留，方便重現。[閱讀整併前該 revision 的 README](https://github.com/NatLee/es-keyword-query/blob/03e6a4da27e53f74012964c064b2179ef4f70113/README.md)。封存的程式碼不會再收到修正，後續更新請追蹤持續維護的 repo。
