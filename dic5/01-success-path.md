# 01 Identify Which Success Path：DietSense 走哪一條 AI 成功路徑

> 對應 DIC5 說明第 1 點「Identify which success path for AI techniques」。
> 分類依據：課程 Notion「AIoT-L17 DL From zero to Hero」的大綱第 3 點「top 5 DL success path ⇒ RNN, CNN Essential, Transformer, AE, …」，以及 L17「Advanced topic」列出的前沿技術。另外參考同學作業的做法，再用「應用領域」的角度交叉確認。

## 一、結論

**DietSense 走的是 Transformer 這條成功路徑，具體位置是「Transformer → 預訓練大型語言模型（Foundation Models / LLMs）→ 推理與代理式 AI（Reasoning & Agentic AI）」。**

更精確的描述是：

> **Tool-grounded, uncertainty-aware Agentic AI on Foundation Models, applied to dietary assessment.**
> 以 Foundation Model 為底層、以工具與資料庫錨定數值、並量化不確定性的代理式 AI，應用於飲食熱量評估。

DietSense 不訓練自己的模型。它使用現成的 LLM 理解語言、規劃工具呼叫，再把數值交給資料庫與確定性程式（見 [design.md](../openspec/changes/add-dietsense-agent/design.md) Decision 1、2）。

## 二、用老師的「DL success path」逐條檢查

| DL success path | 代表技術 | 典型成功領域 | DietSense 有沒有用到 | 理由 |
|----------------|---------|-------------|--------------------|------|
| **Transformer** | Self-attention、預訓練語言模型、LLM、function calling | 自然語言理解、生成、對話、代理 | ✅ **主路徑** | 問題的核心是理解「一碗加蛋的牛肉麵，湯喝一半」這類口語：意圖分類、食物與份量抽取、決定呼叫哪個工具，都是 LLM 的強項；不需要自己蒐集標註資料訓練模型 |
| CNN | 卷積、ResNet、影像分類與偵測 | 電腦視覺、拍照辨識食物 | ⏳ 未來工作 | 目前只支援文字輸入；拍照估熱量的 MAPE 仍有 24–36%（docs/03 [R3][R5]），列為 Future Work，屆時會用多模態 LLM（內部是 ViT／CNN 視覺編碼器）而不是自己訓練 CNN |
| RNN | LSTM、GRU、序列預測 | 時間序列、語音 | ❌ 不使用 | 7 日趨勢與暴食-節食偵測用規則判斷（spec `dietary-safety-guard`）。資料只有個人數天的記錄，訓練序列模型會過擬合，也無法向使用者解釋 |
| AE（Autoencoder） | 編碼-解碼、重建誤差 | 異常偵測、降維、生成 | ❌ 不使用 | 異常飲食模式可用 AE 偵測，但安全規則必須可解釋、可測試（攔截率 100% 的目標），所以選擇確定性規則 |
| 其他（生成式：GAN、Diffusion、Flow Matching） | 機率分布生成 | 影像、影片生成 | ❌ 不使用 | DietSense 不需要生成影像或資料 |

**判斷依據**：「問題的輸入是什麼」與「需要的保證是什麼」。DietSense 的輸入是口語文字，所以落在 Transformer 路徑；需要的保證是「數字有來源、不確定性誠實、安全」，所以不能讓模型自己產生數值，必須走「LLM 規劃 + 工具錨定」的代理式設計。

## 三、用應用領域的角度交叉確認

同學的作業用「應用領域」列出深度學習的成功路徑。用同樣的角度看 DietSense：

| 角色 | 應用路徑 | DietSense 中的位置 |
|------|---------|-------------------|
| **主路徑** | Reasoning & Agentic AI（以 Foundation Models / LLMs 為底層） | ③ Planner：決定呼叫哪些工具、何時追問、何時輸出 |
| 輔助路徑 1 | Natural Language Processing（資訊抽取） | ② 意圖分類與食物、份量、修飾詞抽取 |
| 輔助路徑 2 | Information Retrieval / RAG | ④ 食藥署資料庫、台式料理庫、USDA 的檢索與排序 |
| 輔助路徑 3 | Medical / Health AI（領域知識） | ⑥ 每日飲食指南、Mifflin-St Jeor、安全下限 |
| 輔助路徑 4 | Recommendation | ⑦ 缺口分析與替換建議 |
| 未來路徑 | Multimodal AI | 拍照輸入（不在 Proposal 範圍） |

兩種角度的結論一致：**Transformer 系的 Foundation Model 是底層，代理式 AI 是核心範式，營養領域是應用場域。**

## 四、這條路徑的技術演進（早期技術 → 關鍵突破 → 主流技術 → 前沿研究 → 未來方向）

聚焦在「用 AI 做飲食評估」這個問題上：

| 階段 | 技術 | 解決了什麼、留下什麼問題 |
|------|------|------------------------|
| **早期技術** | 24 小時回憶法、紙本飲食記錄、手動資料庫 App（MyFitnessPal）、以 CNN 做食物影像分類 | 有資料來源，但記錄負擔高、持續度低（MyFitnessPal 記錄頻率 12 週內由每週 5.4 天降到 1.4 天）；影像分類只知道「是什麼」，不知道「多少」 |
| **關鍵突破** | Transformer 與預訓練 LLM；Chain-of-Thought 推理；檢索增強生成（RAG）；工具使用（ReAct、Toolformer） | 模型能理解口語、分步推理，並透過工具查資料，讓「一句話記錄一餐」變得可行 |
| **主流技術（2025–2026）** | LLM 直接估熱量（文字或照片）；資料庫錨定的 Agent（Open-KNEAD 錨定 USDA 食品代碼）；NutriBench、DiningBench 等評估基準 | 方便，但純 LLM 的數字無來源；照片估熱量 MAPE 仍有 24–36%；多數系統只給單一數字 |
| **前沿研究** | 不確定性量化（semantic entropy）、何時該追問（CLAM、KnowNo 的 conformal 追問）、無分布假設的區間校準（conformal prediction）、可驗證獎勵的強化學習（GRPO） | 讓 Agent「知道自己不知道」，用統計保證決定何時追問、區間要多寬 |
| **未來方向** | 個人化自適應校準（adaptive conformal、test-time adaptation）、多模態（照片 + 語言補充）、小型模型本機部署、臨床驗證 | 讓區間隨使用者校準、在保護隱私下運作，並用臨床研究驗證健康成效 |

**DietSense 在演進中的位置**：站在「主流技術」上（LLM + 資料錨定 Agent），往「前沿研究」推進一步：把 conformal prediction 用在**熱量區間校準**與**追問決策**，這就是 DIC5 要加入的進階核心技術（見 [02-advanced-techniques-MNO.md](02-advanced-techniques-MNO.md)）。

## 五、為什麼不選其他路徑（取捨）

| 替代路徑 | 可能的做法 | 不選的原因 |
|---------|-----------|-----------|
| 自己訓練 CNN 做拍照估熱量 | 收集台式料理照片與秤重資料，訓練偵測與份量回歸 | 需要大量標註與秤重資料，Proposal 時程做不到；看不見的油脂與湯量是拍照的根本限制 |
| 微調一個營養專用 LLM | 用營養問答資料微調 | 營養資料庫會更新，微調後難以追溯數字來源（design Decision 2） |
| 端到端由 LLM 估數字 | 直接請 LLM 回答熱量 | 數字無來源、可能幻覺；但仍列為必測基準，用實驗回答它是否其實夠好（Open-KNEAD 的反證） |
