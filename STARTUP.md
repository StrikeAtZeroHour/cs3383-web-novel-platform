# 啟動指南（How to Run）

## 一行搞定

雙擊 `run-local.cmd`。

也可以從終端機執行：

```powershell
.\run-local.cmd
```

---

## 它會做什麼

1. 自動切換到 `src/`，用專案內的 `.venv`
2. 依 `requirements.txt` 檢查並安裝缺少的套件
3. 套用資料庫遷移（`migrate`）
4. 啟動開發伺服器

這四步都在一個視窗裡完成，不需要你手動輸入任何指令。

---

## 起來之後

| 頁面 | 網址 |
|---|---|
| 前台首頁 | <http://127.0.0.1:8000/> |
| 後台管理 | <http://127.0.0.1:8000/admin/> |

按 `Ctrl + C` 停止伺服器。

---

## 示範帳號

| 帳號 | 密碼 | 角色 |
|---|---|---|
| `admin` | `admin12345` | 超級管理員（可進後台） |
| `alice` | `demo12345` | 一般使用者 |
| `bob` | `demo12345` | 一般使用者 |

---

## 進階

```powershell
.\run-local.cmd 8080           # 換 port
.\start-server.cmd --no-deps   # 跳過套件檢查，啟動更快
```

要跑測試、編譯翻譯、重置資料庫等，請參考 `ENVIRONMENT.md`。
