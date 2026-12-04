---
name: bc-order-option-pipeline
description: 新增或修改咖啡／咖啡豆的訂單選項（杯量、濃度、奶量、奶類、研磨、烘焙、產地、茶種、加料 extra_options），或排查「選項在某一層沒顯示／前後台不一致」時使用。涵蓋選項定義、訂單資料組裝、API、員工端卡片、訂單詳情六層同步，以及 migration 與驗證腳本。
---

# 訂單選項同步（六層，改 key 要一層一層對）

## 0. 先判斷症狀落在哪一層
| 症狀 | 多半是 |
|---|---|
| 詳情頁有、購物車沒有 | 購物車端渲染沒讀該 key（`static/js/bc-slideout-cart.js`／`cart/` 模板） |
| 下單成功但 API 少了欄位 | `option_definitions.py` 沒定義 key，或 `get_items_with_chinese_options()` 沒映射 |
| API 有、員工端不顯示 | 渲染器讀錯欄位名（`xxx_cn` vs `xxx`）或漏在 `extra_options_cn` |
| 某支渲染器有、別支沒有 | **子渲染器硬編碼了選項 HTML**（已知 4 支） |

## 1. 唯一真實來源：`eshop/models/option_definitions.py`
- `OPTION_GROUPS`（咖啡）／`BEAN_OPTION_GROUPS`（豆）／`get_bean_option_groups()`；
  每組 `key / label / icon / default / choices`，`choices` 為 `(值, 中文, 可選副標)`。
- 各商品在 Admin 勾選啟用哪些組（`CoffeeItem` / `BeanItem` 的 `option_*` 欄位）；**組內選項值全域固定**。
- 新增一個選項＝① 這裡加 key 與 choices → ②（必要時）model 加欄位 → ③ `makemigrations` → ④ 往下第 2~5 層補映射。

## 2. 訂單資料組裝：`eshop/models/order.py`
- `get_items_with_chinese_options()`（約 L743）：原始值 → `cup_level_cn / strength_level_cn / milk_level_cn /
  grinding_level_cn / weight_cn`，以及 `extra_options_cn` + `extra_options_labels` + `extra_options_icons`
  （三個 dict 要同進同出；少一個 UI 就掉中文或掉圖示）。
- `get_order_display_items()`（約 L367）：HTML／收據版，同樣的 key 要一起補。
- 舊訂單沒有 `extra_options` → 保留 legacy fallback（約 L647），別順手刪。

## 3. API：`eshop/serializers.py`
- `serialize_order()`（約 L92）只是呼叫上面的方法把 items 放進回應。
  **不要在 serializer 重寫 mapping**，否則和第 2 層分岔（早期踩過）。

## 4. 員工端渲染器（改選項一定要全部掃過）
- 訂單卡片：`static/js/staff-order-management/base-order-renderer-v2.js:461 _renderItemOptions()`
- 訂單詳情 modal：`static/js/staff-order-management/common-utils.js:138 renderOrderItems()`
- **硬編碼高風險 4 支**：`renderers-v2/{completed,ready,preparing,payment-pending}-orders-renderer-v2.js`
  ＋ `queue-manager.js`。動手前先 `grep -rn 'option-item' static/js/` 確認有沒有寫死。
- 讀值鐵律：`item.strength_level_cn || item.strength_level`（API 給英文 key，中文優先）。

## 5. 樣式（不要新增）
`.bc-options-row`（flex/wrap/gap 8）＋ `.option-item`（nowrap）＋ `.ov`（白字），定義在 `static/css/bc-components.css`。

## 6. 收尾檢查
1. `python3 manage.py makemigrations --check` 必須乾淨；資料搬移寫 data migration，不在 view 寫死。
2. `python3 manage.py check`。
3. 改到 `static/js|css` → **同步升 `?v=YYYYMMDDx`**（WhiteNoise 快取 1 年）。
4. 驗證腳本挑一支：`docs/verify/verify_cup_strength_option.py`、`verify_coffee_roast_option.py`、
   `verify_coffee_tea_type_option.py`、`verify_bean_group_order.py`、`cdp_verify_oz_label.py`、
   `cdp_verify_roast_active.py`（環境見 `docs/verify/CDP_SETUP.md`）。
5. 手動走完：詳情頁 → 購物車 → 送出 → 員工端卡片 → 訂單詳情，五處文字一致。
