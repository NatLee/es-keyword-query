[English](tour.md) | 繁體中文 · [回到 README](../README.zh_tw.md)

# 封存 repo 導覽

這個 repo 的程式碼仍可建置與執行，方便重現舊版行為。以下截圖都是用 `docs/` 裡的腳本（`capture-server.py`、`capture-access.py`、`capture-reference.py`、`capture-workflow.py`）與 `server/tests/` 的瀏覽器檢查，從目前這個版本實際擷取的；畫面中的資料全為合成資料。

## 編譯器工作台（選用的伺服器）

用 `&`、`|`、`!`、`~` 寫出運算式，選擇精確或原始模式並設定預設的 phrase slop，就能看到 Rust 編譯器實際輸出的 `query_string`。每個子句依書寫順序列出並標示連接詞；點選任一子句可查看它的種類、連接方式、是否被排除以及所屬的上層。語法錯誤會以和函式庫相同的結構化訊息回報。

![編譯器工作台：編譯後的 query_string 與子句清單](images/server-compiler.png)

介面會跟隨系統的深淺色設定，在小螢幕上則收合成單欄。

| 深色 | 手機 |
|---|---|
| ![深色配色下的編譯器工作台](images/server-compiler-dark.png) | <img src="images/server-compiler-mobile.png" alt="390 px 寬的編譯器工作台" width="280" /> |

## Connections and access（連線與存取）

誰可以呼叫編譯器，全部集中在同一頁管理：已連結的 GitHub／Google 身分、個人 API 金鑰、OAuth 應用程式授權、用量與稽核紀錄；管理員另外可以設定註冊政策、審核註冊申請並查看歷程、管理已註冊的應用程式與本機帳號。頁面較長，所以附有區段索引方便跳轉。

![Connections 頁面：已連結的身分與 API 金鑰](images/server-connections.png)

API 金鑰只在建立當下顯示一次，之後清單只會列出前綴、scope、audience 與到期時間。稽核紀錄會統計每日實際發生的 API 與 MCP 操作，並逐筆列出請求與結果。

| API keys | Usage and audit |
|---|---|
| ![API 金鑰表單與金鑰清單](images/access-01.png) | ![用量統計、每日圖表與請求表格](images/access-02.png) |

OAuth 用戶端請求授權時，同意頁顯示的是一份固定的請求：scope、確切的 resource 與到期時間都會列出，而且無法在表單中修改。

<img src="images/access-03.png" alt="OAuth 同意卡片，列出請求的 scope、resource 與到期時間" width="520" />

<img src="images/server-connections-mobile.png" alt="390 px 寬、深色配色下的 Connections 頁面" width="280" />

## 首位管理員、登入與註冊

全新安裝不會有預設帳號。第一次開啟時會進入管理員設定；設定完成後，登入頁提供本機密碼表單，GitHub／Google 按鈕在設定好憑證之前會維持停用。註冊要關閉、需經審核還是完全開放，由管理員決定。

| 首位管理員 | 登入 |
|---|---|
| ![首位管理員設定](images/first-login-light-1440.png) | ![登入頁，未設定的供應商按鈕為停用狀態](images/access-login-unconfigured.png) |

| 註冊 | 註冊政策 | 審核申請 |
|---|---|---|
| ![自助註冊表單](images/registration-light-1440.png) | ![註冊政策選項](images/registration-policy-light-1440.png) | ![管理員審核待處理的帳號](images/registration-review-light-1440.png) |

## 離線參考頁

`docs/index.html` 是一個不需要伺服器的靜態頁面。它用八個由 Rust 產生的範例，帶你走過原始輸入、正規化、結構與編譯結果；你可以點選語法樹上的任一節點、把第二個範例加進來當篩選條件、複製查詢，或把檢視結果匯出成 JSON。頁面提供深淺色切換。

![深色主題的離線參考頁](images/reference-desktop.png)

| 淺色 | 手機 |
|---|---|
| ![淺色主題的離線參考頁](images/reference-light.png) | <img src="images/reference-mobile.png" alt="390 px 寬的離線參考頁" width="280" /> |

## 在本機執行

```sh
# Library tests and the CLI inspector
cargo test
cargo run --example inspect -- '(tea|coffee)&shop!ad'

# Optional server with the web interface at http://127.0.0.1:8670
cargo run --manifest-path server/Cargo.toml
```

請從 repo 根目錄啟動伺服器，它才找得到 `server/web`。`ES_SERVER_BIND`、`ES_SERVER_DATA_DIR`、`ACCESS_PUBLIC_URL` 分別用來調整監聽位址、SQLite 資料目錄與對外的 origin；供應商憑證與 setup token 相關的變數列在 `.env.example`。用瀏覽器開啟該位址即可建立首位管理員，也可以執行 `es-keyword-query-server bootstrap <username>`，並從標準輸入提供密碼。參考頁則直接開啟 `docs/index.html` 就行。
