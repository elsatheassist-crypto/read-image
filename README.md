# read-image

用 Google AI API（Gemma 3 27B）進行圖片視覺辨識的 OpenClaw skill。支援文字辨識、圖片描述、截圖分析等場景。

## 功能

- 圖片文字辨識（OCR）
- 圖片內容描述
- 自訂 prompt 的彈性分析
- 純 Python 實作，無額外依賴

## 前置需求

- Python 3
- Google AI API Key（[AI Studio](https://aistudio.google.com/apikey) 免費申請）

## 安裝

1. 複製環境變數範本並填入設定：

```bash
cp .env_example .env
```

2. 編輯 `.env`，填入你的資訊：

```
GEMMA_API_KEY=你的API Key
MODEL=gemma-3-27b-it
ENDPOINT=https://generativelanguage.googleapis.com/v1beta
```

## 使用方式

```bash
# 預設 prompt（繁體中文描述）
python3 scripts/read_image_gemma.py /path/to/image.jpg

# 自訂 prompt
python3 scripts/read_image_gemma.py /path/to/image.jpg "請用英文列出圖中所有數字"
```

### 參數

| 參數 | 必填 | 說明 |
|------|------|------|
| `<圖片路徑>` | ✅ | 圖片的完整路徑 |
| `[prompt]` | ❌ | 自訂提示詞（預設：繁體中文描述） |

## 檔案結構

```
read-image/
├── .env_example      # 環境變數範本
├── .gitignore        # 排除 .env
├── README.md         # 本文件
├── SKILL.md          # OpenClaw skill 定義
└── scripts/
    └── read_image_gemma.py   # 主程式
```

## 技術說明

- **模型**：Gemma 3 27B IT（Google AI API）
- **為何不使用 OpenClaw sessions_spawn**：Gemma 3 27B 不支援 tool calling，透過 sessions_spawn 呼叫會立即失敗。因此直接以 Python HTTP 呼叫 Google AI API 原生端點。
- **通訊方式**：直接呼叫 `POST /v1beta/models/{model}:generateContent`，繞過 tool calling 封裝層。

## Lessons Learned

### 為何不直接用 OpenClaw 內建的圖片分析？

OpenClaw 的 `image` tool 底層使用專屬的圖片分析模型（如 Claude Vision、Gemini Vision），但 `sessions_spawn` 呼叫第三方模型時依賴 tool calling 協定。Gemma 3 27B 是純文字/多模態模型，不實作 tool calling 協定，導致 spawn 後 agent 立即失敗。

**結論**：不支援 tool calling 的多模態模型，必須繞過 agent 框架，直接呼叫底層 API。


### 為何需要 MODEL 和 ENDPOINT 參數化？

雖然預設使用 Gemma 3 27B，但 Google AI API 會持續推出新模型。將模型名稱和端點抽離，未來更換模型只需修改 `.env`，無需改動程式碼。

### OCR 精度限制

Gemma 3 27B 的 VLM 能力足以應付一般場景描述和清晰文字辨識，但對於形近字（如「轉/釋」、「值/效」）仍有誤判。若需要高精度 OCR，建議搭配專用 OCR 模型（如 Google Cloud Vision API）。
