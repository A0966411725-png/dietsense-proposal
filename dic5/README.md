# DIC5：Proposed Scheme with Advanced Core Techniques

作業說明：
1. Identify which success path for AI techniques
2. Find potential techniques for you to use and article summary table

繳交：
1. 對話
2. Part of your Intro / related work / proposed scheme for your final project use article summary table and 資訊圖表

## 作業對照

| 要求 | 成果 | 檔案 |
|------|------|------|
| 1. Identify which success path | 依課程 L17 的「top 5 DL success path（RNN、CNN、Transformer、AE…）」逐條檢查：DietSense 走 **Transformer → Foundation Models → Reasoning & Agentic AI**；再用應用領域交叉確認，並整理技術演進（早期技術 → 關鍵突破 → 主流技術 → 前沿研究 → 未來方向） | [01-success-path.md](01-success-path.md) |
| 2. Potential techniques + article summary table | 依 M → N → O：16 列文獻摘要表（由舊到新）、7 階段方法演進；提出 5 個進階核心技術（T1 混合檢索、T2 一致性信心、T3 conformal 追問、T4 conformal 區間、T5 自適應校準）；方法優缺點評論與 SWOT 4×5 | [02-advanced-techniques-MNO.md](02-advanced-techniques-MNO.md) |
| 文獻查證 | 19 篇新文獻（A1–A19）全部用 arXiv、Crossref、Semantic Scholar 核對題名、作者與出處 | [03-reference-verification.md](03-reference-verification.md) |
| 繳交 1：對話 | 這次 DIC5 的對話紀錄（使用者與 Claude 的文字原文、工具操作摘要、作業截圖） | [conversation/DIC5-conversation.pdf](conversation/DIC5-conversation.pdf)（[Markdown](conversation/DIC5-conversation.md)） |
| 繳交 2：Intro / Related work / Proposed scheme | IEEE 格式的英文章節（4 頁）：Introduction 的 success path 定位、Related Work 的文獻摘要表、Proposed Scheme 的架構圖與公式、Judgement 與 SWOT 表、Discussion | [pdf/DietSense_DIC5_advanced_scheme.pdf](pdf/DietSense_DIC5_advanced_scheme.pdf)、[Overleaf zip](overleaf/DietSense_DIC5_section.zip)、[LaTeX 原始檔](latex/) |
| 繳交 2：資訊圖表 | A4 橫式、9 個編號區塊 | [infographic/dic5-infographic.pdf](infographic/dic5-infographic.pdf)（[PNG](infographic/dic5-infographic.png)） |

## 和系統設計的關係

進階技術已寫進 OpenSpec 的 [design.md](../openspec/changes/add-dietsense-agent/design.md)（Advanced Core Techniques 一節與 Decisions 10–13），並更新三個規格（新增 3 個測試情境）與三項任務的說明。`openspec validate --all --strict` 通過，[DESIGN.md](../DESIGN.md) 已重新產生。

原本的參數（τ = 0.80、w0 = 0.10、α = 0.50、β = 0.15）保留為**校準前的預設值**，所以 DIC4 論文的內容仍然成立；DIC5 補上的是「W6 用什麼方法校準」。

## 參考了什麼

- 課程 Notion「AIoT-L17 DL From zero to Hero」：success path 的分類與 Advanced topic 的前沿技術。
- 同學的 ChatGPT 對話：只參考作業的進行順序與 M → N → O、SWOT 4×5 的格式；內容與文獻都是自行查證撰寫。

## 重新產生

```bash
python scripts/export_conversation.py <對話紀錄.jsonl> 2026-12-09T06:17:00Z dic5/conversation "DIC5 對話紀錄：DietSense 的 Success Path 與進階核心技術"
```

LaTeX 章節可直接上傳 Overleaf（New Project → Existing project (.zip) → 選 `overleaf/DietSense_DIC5_section.zip` → Recompile）。
