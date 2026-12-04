---
name: bc-docs-hygiene
description: 整理 Between Coffee 給 AI 讀的文件（`.clinerules`、`docs/INDEX.md`、`task_progress.md`、memory bank、`docs/archive/`）：跑大小預算檢查、把結案段落封存成 archive、補索引、避免每次對話注入量爆掉。當使用者說「文件太大」「整理進度」「存檔」「docs 超標」「規則太長」時使用。
---

# 文件衛生（守住 token 預算）

## 1. 先量：`python3 scripts/docs_size_check.py`
`--quiet` 只印超標項目。預算寫在 `scripts/docs_size_check.py` 的 `WATCHED`：

| 檔案 | 上限 | 理由 |
|---|---|---|
| `.clinerules/*.md` | 12,000 B | 每次對話整份注入 |
| `task_progress.md` | 12,000 B | 只留現況 |
| `docs/INDEX.md` | 8,000 B | 索引要短 |
| `.cline/skills/*/SKILL.md` | 6,000 B | 技能本體；細節丟 `docs/` |
| `betweencoffee_memory_bank/0[045]*.md` | 12,000 B | 只留摘要 |
| `betweencoffee_memory_bank/0[13]*.md` | 40,000 B | 架構／規範 |
| `docs/guides/*.md`、`uiux-full-reference`、`CDP_SETUP` | 40K／45K／45K | 按需讀 |

`docs/archive/**`、`docs/reports/**` 不在檢查範圍（只用 `grep`）。

## 2. 超標標準處理流程
1. 挑出「**已結案**」或「歷史日誌」段落（有明確結束日、之後不再更新者）。
2. 原封不動切到 `docs/archive/task_progress_YYYYMMDD_<topic>.md`，檔頭加 3 行：
   `# YYYY-MM-DD：<主題>（已結案，封存）` ＋ `> 由 task_progress.md 於 <日期> 封存。`
3. 活文件只留 1–3 行摘要＋指向 archive 的路徑（保留可追溯性，別整段刪掉線索）。
4. 重跑 `docs_size_check.py` 到全綠（exit 0）。
5. 內容屬於「重複流程」而非「現況」→ 改成 `.cline/skills/<name>/SKILL.md`，不要塞回 `.clinerules`。

## 3. 改 `docs/INDEX.md` 的規矩
- 活文件表每列＝`路徑 | 一句話內容 | 大小／何時讀`；archive 表列出「何時才 grep」。
- INDEX 只有 8,000 B ⇒ **加一列就要等量精簡**：優先砍同列冗語（「的報告」「完整」）、合併同類 archive 列、
  把「執行方式詳見 X」縮成「見 `X`」。
- 新增活文件（`docs/*.md` 或 `docs/guides/*.md`）必須同時進 INDEX，否則下次找不到。

## 4. 改 `.clinerules` 的規矩
- 只留「每次對話都要」的東西；§7 已知地雷**不可移出**（規則保證在 context，技能只在描述命中時才載入，
  漏觸發就等於沒有）。
- 加內容前先想：能不能寫進 skill？能不能只留一行指標？
- 每次改完都要 `python3 scripts/docs_size_check.py`（12,000 B 很緊，一不小心就超）。

## 5. 一次性報告放哪
- 任務報告／遷移紀錄 → `docs/reports/`（`docs` 頂層只放長青文件）。
- 舊檔不要刪，改名封存就好（歷史決策常被回頭引用）。

## 6. 收尾
- 有動到檔案引用（改路徑、搬 partial）→ `python3 manage.py check`。
- commit 前綴：`docs:`（純文件）／`chore:`（腳本、預算）。
- 回報時給「檔案:行號」與前後 bytes 對照，不要貼整段文件。
