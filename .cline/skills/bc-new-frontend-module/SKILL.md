---
name: bc-new-frontend-module
description: 新增或修改 Between Coffee 的 bc- 前綴前端模組（CSS/JS/partial），例如首頁或 about 頁的區塊、卡片帶、頁尾、字輪、裝飾線稿。當使用者說「加一個區塊」「改 bc-xxx 的樣式或行為」「首頁某段調整」「做一個新模組」時使用。
---

# bc-* 前端模組開發流程

## 1. 先找同類（不要發明新樣式體系）
- `grep -rn "bc-" static/css | head -30` 看有沒有現成元件（`.bc-card` / `.bc-btn` / `.bc-input` / `.bc-order-collapse`…）。
- `ls templates/betweencoffee_delivery/partials/` 找可借用的 partial（命名 `bc_<名>.html`）。
- 顏色／字型只用 `.clinerules/uiux-core.md` 的變數與值，不引入新色、不用漸變色。

## 2. 建三個檔（kebab-case；partial 用底線）
- `static/css/bc-<名>.css`
- `static/js/bc-<名>.js`（檔頭照既有慣例寫：模組名＋移植來源＋日期＋掛載位置＋行為條列＋效能說明）
- `templates/betweencoffee_delivery/partials/bc_<名>.html`

## 3. 模板引用（必須跟新檔同一次 commit；曾漏檔導致正式站 404）
- partial：`{% include 'betweencoffee_delivery/partials/bc_<名>.html' %}`
- 樣式／腳本走該頁的 extra_css／extra_scripts 區塊，並帶版號 `?v=YYYYMMDDx`
  （同日第二次改換字母 a→b→c；WhiteNoise 快取 1 年，沒升版等於沒更新）

## 4. 驗證（三項都過才算完成）
1. `python3 manage.py check` → 0 issue
2. 跑一支 `python3 docs/verify/cdp_verify_<主題>.py` → 全 PASS（CDP 啟動見 `docs/verify/CDP_SETUP.md` 前 80 行）
3. 瀏覽器 console 無 error；目標尺寸（手機 ≤767／桌面 ≥1200）實測過

## 5. 收尾
- `python3 scripts/docs_size_check.py`
- 新的深度知識寫進 `docs/<主題>.md`，並在 `docs/INDEX.md` 加一行

## 地雷（忘了就重踩）
- 改任何 `static/js` / `static/css` **一定要升 `?v=`**
- 新檔要跟引用它的模板同一次 commit，push 後用
  `git ls-tree -r origin/main --name-only static/css static/js | grep <檔名>` 對照
- 浮動購物車 z-index ≥ 100000；`#bc-fullmenu` 99995 ＜ `.bc-attract-buy` 99999
- `hidden` 屬性在 `#bc-brand-stage` 內無效（作者 CSS 的 `display:flex` 會壓過 UA 規則）
