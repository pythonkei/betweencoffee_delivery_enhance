# 2026-11-23 — `.bc-attract-profile` 頭像無法載入（Facebook token 過期）

> 已封存的細節紀錄。現況摘要見 `task_progress.md`。

## 症狀

登入 Facebook 帳號後，全站 nav 的 `.bc-attract-profile` 圓鈕沒有頭像（破圖／空白），
Google 帳號正常。

## 根因（實測）

`betweencoffee_delivery/views.py::_get_user_avatar()` 原本把**使用者的** Facebook access token
直接拼進頭像 URL：

```
https://graph.facebook.com/v3.0/<uid>/picture?type=square&height=96&width=96&access_token=<user token>
```

- FB 帳號 `fb_kei`（uid `10162034773009177`）的 `extra_data` 只有
  `first_name / id / last_name / name`，**沒有 `picture`**（allauth 的 FB `FIELDS` 未含頭像）
  ⇒ 一定走 token URL 分支。
- 該 token `expires_at = 2026-11-20 10:56 UTC`（有效期約 60 天）⇒ 過期後 Graph 回
  **HTTP 400 `application/json`**：

```json
{"error":{"message":"Error validating access token: Session has expired on Friday, 20-Nov-26 02:56:27 PST...","type":"OAuthException"}}
```

`<img>` 拿到 JSON ⇒ 破圖。附帶問題：使用者 access token 會出現在每一頁 HTML 原始碼中。

Google 帳號（`kei` / `heaheahea`）走的是 `extra_data["picture"]` 的
`lh3.googleusercontent.com/...=s96-c`，不需 token ⇒ 一直正常（實測 HTTP 200 `image/png` 96×96）。

## 修法

1. **後端頭像代理**（新增）`betweencoffee_delivery/views.py::facebook_avatar(request, uid)`
   + URL `path("avatar/facebook/<str:uid>/", facebook_avatar, name="facebook_avatar")`。
   - 用 **App access token**（`client_id|client_secret`，**不會過期**）抓
     `https://graph.facebook.com/v22.0/<uid>/picture?type=large` → 實測 200 `image/jpeg` 200×200（12,236 B，真正的頭像）。
   - secret 只在後端使用 ⇒ 前端只看到 `/avatar/facebook/<uid>/`，**secret／使用者 token 都不外露**。
   - 失敗時退回不帶 token 的 `/picture`（Facebook 一律回一張有效圖片，不會 400）；仍失敗 → 404。
   - 只代理站上真的存在的 `SocialAccount(provider="facebook", uid=...)`（避免任意列舉）；uid 非數字 → 404。
   - 圖片寫入 Django cache 24h（Render free 無 Redis ⇒ 預設 LocMemCache），回應帶
     `Cache-Control: public, max-age=86400` 讓瀏覽器再快取一天。實測第二次請求直接命中 cache（位元組完全相同）。
2. **`_get_user_avatar()`**：Facebook 分支不再讀 `socialtoken_set`，改回
   `reverse("facebook_avatar", kwargs={"uid": uid})`；沒有 App 憑證時才退回公開的
   `graph.facebook.com/v22.0/...` URL。Graph 版本常數 `FB_GRAPH_VERSION = "v22.0"`（原 v3.0）。
3. **前端保險**（`templates/layouts/nav.html`）：頭像 `<img>` 加 `referrerpolicy="no-referrer"`
   與**內嵌 `onerror`**（`defer` JS 可能晚於 error 事件，故不用外部 JS）：
   隱藏 img → 顯示同層的 `<span class="icon icon-person c-icon" style="display:none">` →
   並把圓鈕外框補回（CSS `:has(.bc-attract-profile__avatar)` 會取消外框）。
   內嵌 style 切換可避開 `hidden` 屬性被作者 CSS 蓋掉的問題；**未動 CSS／JS 檔 ⇒ 無版號變更**。

## 驗證（2026-11-23，本機 runserver 8082 + Playwright）

- `manage.py check`：0 issue。
- 代理：`GET /avatar/facebook/10162034773009177/` → 200 `image/jpeg` 12,236 B，
  與 App token 直接抓的檔案 **sha1 相同**（`ac0e58b6…`）；第二次 200（cache 命中）；
  `/avatar/facebook/123456789/`（不存在帳號）與 `/avatar/facebook/abc/` → 404。
- 頁面（`fb_kei` 登入）：`<img src="/avatar/facebook/10162034773009177/">`，
  全頁 **不含 `access_token`**；瀏覽器 `complete=true`、`naturalWidth=200`、盒 50×50（1440）、36×36（390）、`overflowX=false`。
- onerror 保險：把 src 改成不存在的檔 → img `display:none`、person 圖示 `display:block`（font-size 22.4px）、
  外框 `1px rgb(153,153,153)`、圓角 50%、尺寸仍 50px；console 只有那筆刻意的 404。
- 回歸：匿名訪客 = `icon icon-person c-icon`（無 img、外框 1px #999）；Google 帳號 = `lh3…` 96×96 正常載入；0 console error。

## 部署提醒

`autoDeploy` 仍為關閉 ⇒ push 後需在 Render dashboard 按 **Manual Deploy**。
本次改動：`betweencoffee_delivery/views.py`、`betweencoffee_delivery/urls.py`、
`templates/layouts/nav.html`（無 static 檔變更 ⇒ 不需升 `?v=`）。
