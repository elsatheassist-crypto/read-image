#!/usr/bin/env python3
"""
read_image_gemma.py — 用 Google AI API (gemma-3-27b-it) 讀取圖片並回傳文字描述

用法:
    python3 read_image_gemma.py <圖片路徑> [prompt]

範例:
    python3 read_image_gemma.py /path/to/image.jpg
    python3 read_image_gemma.py /path/to/image.jpg "請用繁體中文描述這張圖片的所有文字內容"
"""

import base64
import http.client
import json
import sys
import os
from urllib.parse import urlparse

# ── 讀取 .env 檔（放在 script 同目錄） ──────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(SCRIPT_DIR, "..", ".env")

def load_env(env_path):
    """解析 .env 檔並寫入環境變數"""
    if not os.path.exists(env_path):
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

load_env(ENV_FILE)
# ──────────────────────────────────────────────────────

API_KEY = os.environ.get("GEMMA_API_KEY", "")
MODEL   = os.environ.get("MODEL", "")
ENDPOINT = os.environ.get("ENDPOINT", "")

if not API_KEY:
    raise RuntimeError("請在 .env 檔設定 GEMMA_API_KEY")
if not MODEL:
    raise RuntimeError("請在 .env 檔設定 MODEL")
if not ENDPOINT:
    raise RuntimeError("請在 .env 檔設定 ENDPOINT")


def read_image_as_base64(image_path: str) -> str:
    """讀取圖片並回傳 JPEG base64 字串（不含 data URI prefix）"""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"找不到圖片: {image_path}")
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def call_gemma(image_base64: str, prompt: str) -> str:
    """直接呼叫 Google AI API，回傳模型文字回應"""
    payload = {
        "contents": [{
            "role": "user",
            "parts": [
                {
                    "text": prompt
                },
                {
                    "inlineData": {
                        "mimeType": "image/jpeg",
                        "data": image_base64
                    }
                }
            ]
        }]
    }

    parsed = urlparse(ENDPOINT)
    host = parsed.hostname
    base_path = parsed.path

    conn = http.client.HTTPSConnection(host, timeout=30)
    try:
        headers = {"Content-Type": "application/json"}
        conn.request("POST", f"{base_path}/models/{MODEL}:generateContent?key={API_KEY}",
                     body=json.dumps(payload), headers=headers)
        resp = conn.getresponse()
        body = resp.read().decode("utf-8")
    finally:
        conn.close()

    if resp.status != 200:
        raise RuntimeError(f"API 錯誤 ({resp.status}): {body}")

    data = json.loads(body)

    # 取出文字回應
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError) as e:
        raise RuntimeError(f"回應格式不符預期: {json.dumps(data, indent=2, ensure_ascii=False)}")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 read_image_gemma.py <圖片路徑> [prompt]")
        sys.exit(1)

    image_path = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else "請用繁體中文描述這張圖片中的所有文字內容。"

    print(f"讀取圖片: {image_path}", file=sys.stderr)
    print(f"使用模型: {MODEL}", file=sys.stderr)

    image_b64 = read_image_as_base64(image_path)
    result = call_gemma(image_b64, prompt)
    print(result)


if __name__ == "__main__":
    main()
