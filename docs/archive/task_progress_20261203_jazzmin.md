# Admin 後台 django-jazzmin 3.0.5 ＋品牌化微調（2026-12-03，已上線 `95bd8ca4`）

> 2026-12-06 自 `task_progress.md` 封存（該檔只留現況；此為已完成任務的完整紀錄）。

**Admin 後台啟用 django-jazzmin 3.0.5＋品牌化微調（2026-12-03）— ✅ 已上線（`95bd8ca4`）**

- `requirements.txt:32` 加 `django-jazzmin==3.0.5`；`settings.py` 用 `try: import jazzmin` → `JAZZMIN_INSTALLED`
  條件式 `INSTALLED_APPS.insert(0, "jazzmin")`（沿用同檔既有 `DAPHNE_INSTALLED` 寫法）。
  **關鍵**：本機系統 `python3` 是 **3.8**，jazzmin 需 **≥3.10** ⇒ 若無條件寫死，3.8 的 runserver 會直接
  `ModuleNotFoundError`。實測 py3.10 → `JAZZMIN_INSTALLED=True`（前三個 app `jazzmin, daphne, channels`）、
  py3.8 → `False`（`daphne, channels, eshop`），兩邊 `manage.py check` 皆 0 issue。
- `JAZZMIN_SETTINGS`／`JAZZMIN_UI_TWEAKS`（settings.py:204-245）：`changeform_format: "single"`（不分頁 tabs，
  18 組選項＋氣泡位置一頁看完）、`hide_apps: sites/socialaccount/account`、`order_with_respect_to: eshop→socialuser→auth`、
  品牌文字（`site_title/site_header/site_brand/welcome_sign/copyright`）、FontAwesome icons、
  `custom_css: "css/admin-jazzmin-brand.css"`。
- 新檔 `static/css/admin-jazzmin-brand.css`：隱藏 AdminLTE 預設圓形 logo（只留「Between Coffee」文字）、側欄選中項與
  存檔鈕改品牌金 `#c49b63`、**徽章相容修正**（jazzmin 3.x 內建 BS5，`.badge-success` 等 contextual class 已無底色 ⇒
  補回；`eshop/admin.py:359、396` 的 markup 因此不用改）、`.og-row` 改淺底邊框。此檔只在 jazzmin admin 載入。
- 驗證（本機）：訂單 changelist 徽章 computed `rgb(40,167,69)`、側欄 active `rgb(196,155,99)`、change form 0 個 tabs、
  390px 可用、console 0 error、server log 0 個 500、前台 `/` 與 `/coffee/2/` 仍 200。
- **線上複驗（2026-12-03 11:34 UTC，live）**：`/admin/login/` 200（標題「登入 | Between Coffee 管理後台」、
  `adminlte.min.css`／`jazzmin/css/main.css`／`admin-jazzmin-brand.css` 皆 200、登入鈕 `rgb(196,155,99)`）；
  登入後儀表板側欄深色＋「Between Coffee」、active 項金色、頁尾「Jazzmin 版本 3.0.5」；`/admin/eshop/ordermodel/`
  changelist 徽章恢復（success `#28a745` / info `#17a2b8` / warning `#ffc107` / danger `#dc3545`）；
  `coffeeitem` change form 0 tabs、存檔鈕金色。前台 0 個 jazzmin/adminlte class 洩漏。
- 待辦／注意：① 預覽帳號 `jazzmin_preview`（本機）與本輪線上臨時 `jazzmin_probe` 均已刪除；
  ② `admin-jazzmin-brand.css` 走 jazzmin `{% static custom_css %}`，**無法加 `?v=`**，而 WhiteNoise
  `WHITENOISE_MAX_AGE=31536000` ⇒ 日後改這支 CSS 要**改檔名**（如 `admin-jazzmin-brand-2612.css`）並同步 `custom_css`；
  ③ `changeform_format: single` 的長表單需往下捲（原本就是如此）。
