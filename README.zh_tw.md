[English](README.md) | 繁體中文

![Keyword Vault — 編譯器與關鍵字集合](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/cover.png)

# es-keyword-query 已搬遷至 Keyword Vault

持續維護的 Rust 函式庫、CLI 範例、編譯器工作台，以及繁體中文斷詞預覽，現在都放在 **[NatLee/keyword-vault](https://github.com/NatLee/keyword-vault)**。本 repo 僅保留作為唯讀的歷史入口，新的 issue 與貢獻請改到 Keyword Vault。

整併內容隨 [Keyword Vault PR #9](https://github.com/NatLee/keyword-vault/pull/9) 釋出。函式庫沿用 `es-keyword-query` 套件名稱、`es_keyword_query` Rust 模組、編譯器語法，最低版本仍是 Rust 1.74；完整的 Vault 服務則另有較新的工具鏈需求。

| 用途 | 目前維護位置 |
|---|---|
| Rust 函式庫 | [crates/es-keyword-query](https://github.com/NatLee/keyword-vault/tree/main/crates/es-keyword-query) |
| CLI 與獨立檢視範例 | [編譯器工作台指南](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-workbench.md) |
| 關鍵字集合、編譯器與中文分析介面 | [Keyword Vault](https://github.com/NatLee/keyword-vault) |
| API、OAuth 與 MCP | [現行 API 與連線指南](https://github.com/NatLee/keyword-vault#account-connections-api-and-mcp) |
| 既有編譯器服務的帳號 | [離線帳號遷移](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md) |
| 遷移與執行期驗證 | [整併驗證紀錄](https://github.com/NatLee/keyword-vault/blob/main/docs/consolidation-verification.md) |

## 封存 repo 導覽

這個 repo 的程式碼仍可建置與執行，方便重現舊版行為。以下截圖都是用 `docs/` 裡的腳本（`capture-server.py`、`capture-access.py`、`capture-reference.py`、`capture-workflow.py`）與 `server/tests/` 的瀏覽器檢查，從目前這個版本實際擷取的；畫面中的資料全為合成資料。

### 編譯器工作台（選用的伺服器）

用 `&`、`|`、`!`、`~` 寫出運算式，選擇精確或原始模式並設定預設的 phrase slop，就能看到 Rust 編譯器實際輸出的 `query_string`。每個子句依書寫順序列出並標示連接詞；點選任一子句可查看它的種類、連接方式、是否被排除以及所屬的上層。語法錯誤會以和函式庫相同的結構化訊息回報。

![編譯器工作台：編譯後的 query_string 與子句清單](docs/images/server-compiler.png)

介面會跟隨系統的深淺色設定，在小螢幕上則收合成單欄。

| 深色 | 手機 |
|---|---|
| ![深色配色下的編譯器工作台](docs/images/server-compiler-dark.png) | <img src="docs/images/server-compiler-mobile.png" alt="390 px 寬的編譯器工作台" width="280" /> |

### Connections and access（連線與存取）

誰可以呼叫編譯器，全部集中在同一頁管理：已連結的 GitHub／Google 身分、個人 API 金鑰、OAuth 應用程式授權、用量與稽核紀錄；管理員另外可以設定註冊政策、審核註冊申請並查看歷程、管理已註冊的應用程式與本機帳號。頁面較長，所以附有區段索引方便跳轉。

![Connections 頁面：已連結的身分與 API 金鑰](docs/images/server-connections.png)

API 金鑰只在建立當下顯示一次，之後清單只會列出前綴、scope、audience 與到期時間。稽核紀錄會統計每日實際發生的 API 與 MCP 操作，並逐筆列出請求與結果。

| API keys | Usage and audit |
|---|---|
| ![API 金鑰表單與金鑰清單](docs/images/access-01.png) | ![用量統計、每日圖表與請求表格](docs/images/access-02.png) |

OAuth 用戶端請求授權時，同意頁顯示的是一份固定的請求：scope、確切的 resource 與到期時間都會列出，而且無法在表單中修改。

<img src="docs/images/access-03.png" alt="OAuth 同意卡片，列出請求的 scope、resource 與到期時間" width="520" />

<img src="docs/images/server-connections-mobile.png" alt="390 px 寬、深色配色下的 Connections 頁面" width="280" />

### 首位管理員、登入與註冊

全新安裝不會有預設帳號。第一次開啟時會進入管理員設定；設定完成後，登入頁提供本機密碼表單，GitHub／Google 按鈕在設定好憑證之前會維持停用。註冊要關閉、需經審核還是完全開放，由管理員決定。

| 首位管理員 | 登入 |
|---|---|
| ![首位管理員設定](docs/images/first-login-light-1440.png) | ![登入頁，未設定的供應商按鈕為停用狀態](docs/images/access-login-unconfigured.png) |

| 註冊 | 註冊政策 | 審核申請 |
|---|---|---|
| ![自助註冊表單](docs/images/registration-light-1440.png) | ![註冊政策選項](docs/images/registration-policy-light-1440.png) | ![管理員審核待處理的帳號](docs/images/registration-review-light-1440.png) |

### 離線參考頁

`docs/index.html` 是一個不需要伺服器的靜態頁面。它用八個由 Rust 產生的範例，帶你走過原始輸入、正規化、結構與編譯結果；你可以點選語法樹上的任一節點、把第二個範例加進來當篩選條件、複製查詢，或把檢視結果匯出成 JSON。頁面提供深淺色切換。

![深色主題的離線參考頁](docs/images/reference-desktop.png)

| 淺色 | 手機 |
|---|---|
| ![淺色主題的離線參考頁](docs/images/reference-light.png) | <img src="docs/images/reference-mobile.png" alt="390 px 寬的離線參考頁" width="280" /> |

### 在本機執行

```sh
# Library tests and the CLI inspector
cargo test
cargo run --example inspect -- '(tea|coffee)&shop!ad'

# Optional server with the web interface at http://127.0.0.1:8670
cargo run --manifest-path server/Cargo.toml
```

請從 repo 根目錄啟動伺服器，它才找得到 `server/web`。`ES_SERVER_BIND`、`ES_SERVER_DATA_DIR`、`ACCESS_PUBLIC_URL` 分別用來調整監聽位址、SQLite 資料目錄與對外的 origin；供應商憑證與 setup token 相關的變數列在 `.env.example`。用瀏覽器開啟該位址即可建立首位管理員，也可以執行 `es-keyword-query-server bootstrap <username>`，並從標準輸入提供密碼。參考頁則直接開啟 `docs/index.html` 就行。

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

初始化請依照[目前的首位管理員建立說明](https://github.com/NatLee/keyword-vault#首次登入與建立管理員)操作；系統不會建立任何預設帳號。中文分析預覽使用固定版本的繁體中文詞典，並顯示 token 位移與詞典指紋。斷詞不會偷偷改寫既有的查詢，也不會替你安裝 Elasticsearch analyzer。

![整併後的編譯器工作台實際畫面，含中文分析](https://raw.githubusercontent.com/NatLee/keyword-vault/main/docs/images/consolidation-workbench-desktop-light.png)

## 既有的服務部署

搬移帳號之前，請先讀完完整的[遷移流程](https://github.com/NatLee/keyword-vault/blob/main/docs/compiler-migration.md)。先停掉兩邊的服務，照正常程序對 SQLite 做 checkpoint，產生 dry-run 報告，再搭配一份新的、驗證過的備份實際套用。匯入工具會保留停用、待審核與密碼登入等限制，遇到不支援的 schema 或互相衝突的身分會直接拒絕，而且不會取代目的端的資料庫。

舊的 session、API 金鑰、OAuth 用戶端與授權、用量紀錄都**不會**匯入。使用者需要重新登入；管理員要設定新的供應商 callback origin、重新註冊用戶端，並核發帶有 scope 的憑證。相容操作 `compile_query`、`inspect_query` 與 `extract_terms` 的 payload 和 `compile_error` 契約維持不變，但在新的 origin 上必須明確選取 `queries:read` scope。

舊的原始碼與歷史紀錄仍然保留，方便重現。[閱讀整併前該 revision 的 README](https://github.com/NatLee/es-keyword-query/blob/03e6a4da27e53f74012964c064b2179ef4f70113/README.md)。封存的程式碼不會再收到修正，後續更新請追蹤持續維護的 repo。
