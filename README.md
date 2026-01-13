# Binance 快速取消關注（Playwright）

此專案提供一個使用 Playwright 的 Python 腳本，用於在目標頁面（例如 Binance 的 Following 列表）快速取消關注。此 repo 不會包含任何你的個人資料（例如 `auth.json`）。

注意事項
- 請勿將 `auth.json` 或其他私人檔案加入版本控制（已在 `.gitignore` 排除）。
- 你應自行建立 `auth.json`（Playwright 的 storage_state），腳本會讀取該檔案以使用已登入的 session。

安裝（Windows PowerShell 範例）
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install
```

建立 `auth.json`（手動登入並儲存）
```powershell
python - <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=False)
    ctx = b.new_context()
    page = ctx.new_page()
    page.goto('https://www.binance.com/')
    input('請在瀏覽器完成登入後按 Enter：')
    ctx.storage_state(path='auth.json')
    b.close()
PY
```

使用方法

- 預覽說明：
```powershell
python unfollow_fast.py --help
```

- 取消關注（示例）：
```powershell
# 假設你已在目前目錄有 auth.json，並輸入要處理的 Following 列表網址
python unfollow_fast.py --url "https://www.binance.com/zh-TC/your-following-page" \
    --storage auth.json
```

選項
- `--url`：要取消關注的頁面 URL（必填）。
- `--storage`：Playwright storage_state 檔名（預設 `auth.json`）。
- `--headless`：加上此參數則以無頭模式執行（預設顯示瀏覽器）。

上傳到 GitHub 建議
- 確認 `.gitignore` 包含 `auth.json`、`.venv/` 與日誌檔。
- 建立新 repo，然後執行：
```bash
git init
git add .
git commit -m "Add unfollow_fast tool"
git remote add origin <your-repo-url>
git push -u origin main
```

風險與備註
- 本腳本以 UI 自動化方式操作網站，速度受網站回應與確認對話影響。
- 更快的方法可能需透過抓取並重放網站的 API 請求（需保護憑證與了解風險）。

若要我幫你初始化 git repo 並推上 GitHub（需你的授權與 repo URL），我可以代作。 
