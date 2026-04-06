---
name: read-image
description: 用 Google AI API (gemma-3-27b-it) 讀取圖片並回傳文字描述。當需要辨識圖片中的文字、處理截圖、發票、地址、等任何視覺辨識需求時使用。Trigger: "看圖", "讀圖", "這張圖", "image", "圖片裡", "描述這張圖"
---

# Read Image — 圖片視覺辨識

## 前置設定

使用前必須先複製 `.env_example` 為 `.env`，並填入對應的值：

```bash
cp skills/read-image/.env_example skills/read-image/.env
```

然後編輯 `.env`，填入：
- `GEMMA_API_KEY`：Google AI API Key（必填）
- `MODEL`：模型名稱（預設 `gemma-3-27b-it`）
- `ENDPOINT`：API 基礎網址（預設 `https://generativelanguage.googleapis.com/v1beta`）

未設定 `.env` 檔會導致執行失敗。

## 使用方式

```bash
python3 skills/read-image/scripts/read_image_gemma.py <圖片路徑> [prompt]
```

- `<圖片路徑>`：圖片的完整路徑（必填）
- `[prompt]：選填，自訂提示詞（預設為繁體中文描述）

```bash
# 預設 prompt
python3 skills/read-image/scripts/read_image_gemma.py /path/to/image.jpg

# 自訂 prompt
python3 skills/read-image/scripts/read_image_gemma.py /path/to/image.jpg "請用英文列出圖中所有數字"
```

## 技術細節

- 模型：gemma-3-27b-it（Google AI API）
- 不支援 tool calling，直接呼叫 Google AI API 原生端點
- 詳見 README.md
