# Basalt 版語言修正（Qwen4-35B-A3B）

[English](README.md) · [繁體中文](README.zh-TW.md)

這份修正原本只能用在 SGLang，現在移植到 [Basalt](https://github.com/jesdga95/basalt) v0.7.0 的 Qwen4 引擎（`qwen4exp`）上。修正方式和 [主頁](https://github.com/yi-sudo/qwen4-langfix/blob/main/README.zh-TW.md) 說明的完全一樣，用的也是同一份修正檔 `langfix_v3c.pt`，只轉成 Basalt 讀得懂的格式，沒有重新訓練。修正怎麼建立、模型為什麼會夾雜、怎麼幫其他模型重做，都寫在主頁。

## 解決了什麼問題

Qwen4-35B-A3B 用非英文回答時，常會冒出別種語言的字：日文、韓文、泰文、繁中裡夾雜簡體字，或夾雜英文單字。在 Basalt 上，不開修正時 210 題裡有 109 題夾雜，開了修正降到 18 題，聰明程度沒有下降。

## 成效

同一台機器、同一份模型檔、同一批題目，只差修正關或開：

| 項目 | 不開修正 | 開修正 |
|---|---|---|
| **語言夾雜**（7 種語言 × 30 題，越少越好） | **109/210** | **18/210** |
| GSM8K（前 200 題，greedy） | 194 | 193 |
| HumanEval（164 題，不開思考） | 151 | 153 |

各語言的夾雜題數：

| 語言 | 不開修正 | 開修正 | 不開修正時常見的夾雜 |
|---|---|---|---|
| 德文 | 3/30 | 0/30 | 简体字 |
| 西班牙文 | 1/30 | 0/30 | 漢字 |
| 日文 | 21/30 | 1/30 | 简体字、英文單字 |
| 繁體中文 | 24/30 | 2/30 | 简体字 |
| 泰文 | 26/30 | 13/30 | 简体字、英文單字、西里爾字母 |
| 韓文 | 24/30 | 1/30 | 简体字 |
| 俄文 | 10/30 | 1/30 | 英文單字 |

### 速度

在 Basalt 上，修正不是「量不出影響」：多人同時聊天時會慢約 8%。下表每個設定跑 7 輪取中位數，量的時候 GPU 上沒有其他請求：

| 情境 | 不開修正 | 開修正 | 差異 |
|---|---|---|---|
| 程式題，單一請求 | 606 tok/s | 613 tok/s | +1.1% |
| 程式題，10 個同時（合計） | 2,051 tok/s | 2,015 tok/s | −1.8% |
| 聊天，單一請求 | 420 tok/s | 404 tok/s | −3.8% |
| 聊天，10 個同時（合計） | 1,315 tok/s | 1,206 tok/s | **−8.4%** |

投機解碼的草稿接受率幾乎一樣（93.5% 和 92.8%），所以變慢不是投機解碼造成的。原因還沒確認，可能是多語言聊天時修正比較常改寫輸出，回答長度跟著變。

## 運作方式

- **作用位置：** 輸出頭（output head）的輸入，也就是最後一次 hyper-connection 讀出並做完 norm 的 `mixed`（寬 2048）。
- **公式：** 每一列 logits 都套用 `p = softmax(D·h + b)`、`logits += β · A·p`，在任何取樣步驟之前。取樣步驟包括 penalty、logit_bias、temperature、top-k/top-p、grammar。投機解碼驗證的每一列也一樣套用。
- **開關：** 環境變數 `BASALT_LANGFIX=修正檔路徑`。沒設定時什麼都不載入、不跑任何 kernel，輸出和原版逐位元相同。
- **成本：**
  - 兩個 kernel，可以錄進 CUDA graph。
  - 修正表在 GPU 上占 22.9 MiB。
  - 每次多算一個 248,320 × 24 的 A·p。
- **除錯用：** `BASALT_LANGFIX_STATS=檔案` 會統計每一列被判成哪個語言，每秒寫出約兩次。

## 使用方式

1. 把 `langfix.patch` 套到 Basalt v0.7.0（`bf55f01d`），照平常方式編譯：

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. 直接用 repo 裡的 `langfix.bin`，它就是原 repo 的 [`langfix_v3c.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v3c.pt) 轉出來的。要自己轉，例如重新訓練之後：

   ```bash
   python tools/convert_langfix.py langfix_v3c.pt langfix.bin
   ```

3. 啟動時加上環境變數：

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   啟動 log 出現下面這行，就代表修正有載入：

   ```
   basalt langfix: loaded langfix.bin: 24 languages, n_embd 2048, vocab 248320, beta 1.000
   ```

### 驗證 kernel

`tools/test_langfix.cu` 用隨機的 h 跑 `langfix_apply`，再用 `tools/check_langfix.py` 和 PyTorch 的參考公式（就是 SGLang 版的算法）逐元素比對：

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 13
python tools/check_langfix.py test_langfix.out langfix_v3c.pt
```

## 測試環境

- **引擎：** Basalt v0.7.0 加上本 patch。
- **GPU：** 一張 RTX PRO 6000 Blackwell（96 GB）。
- **模型檔：** 官方的 `Qwen4-35B-A3B-NVFP4.basalt`。
- **執行設定：**
  - 專家全部放在 GPU，KV 用 int8。
  - 10 個 slot，每個 context 64K。
  - MTP 投機解碼，最多 8 個草稿 token。
- **語言夾雜和 GSM8K 的取樣設定：** 和主頁 SGLang 的測試相同，不開思考，temperature 0.7、top_p 0.8、top_k 20。測試腳本是 [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py)、[`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py)。
- **原始輸出：** 每一題的完整回答都在 `results/leak210_basalt_base.json` 和 `results/leak210_basalt_fix.json`。

不開修正的 109/210 比 SGLang 的 85/210 多。兩者的 KV 精度（int8 和 FP4）、投機解碼方式和引擎數值都不同，所以絕對數字不能直接比，只能比同一個引擎下開和關的差別。

## 限制

- **泰文改善有限：** 泰文還有 13/30 題夾雜，大多是泰文句子裡的英文單字，例如 `sheet`、`rather than`。修正目前留了英文小寫字的最低懲罰，讓外來語能保留，所以拉丁字母的夾雜只能減少一部分。主頁的 SGLang 版本也有同樣的限制。
- **多人聊天時會慢約 8%：** 程式題幾乎不受影響，見上面的速度表。
- **只支援 Qwen4：** 只改了 `qwen4exp` 這個模型的程式，其他模型的程式路徑沒有加上。
- **修正檔沒有重新訓練：** 直接沿用 SGLang 上用隱藏狀態訓練的修正檔。兩個引擎的隱藏狀態數值很接近，所以效果差不多。

## 也試過：迴圈轉接器（Looped Qwen4）

我們也在 Basalt 上測了社群的 [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) 轉接器，讓中間 16 層重複跑 3 次。結果它**沒有改善語言夾雜**：不開修正是 104/210，和不用迴圈的 109/210 差不多。

GSM8K（194）和 HumanEval（150）也沒變；LiveCodeBench 跑了 49 題，迴圈版對 29 題、原版對 27 題，差距在隨機波動範圍內。迴圈版還會讓速度掉一半左右，所以我們沒有採用。

## 檔案

| 檔案 | 內容 |
|---|---|
| `langfix.bin` | Basalt 格式的修正檔（24 種語言，24 MB），由 `langfix_v3c.pt` 轉出 |
| `langfix.patch` | Basalt v0.7.0 的修改，共 7 個檔案、約 400 行 |
| `tools/convert_langfix.py` | 把 `langfix_v3c.pt` 轉成 Basalt 讀的 `langfix.bin`（格式寫在檔頭註解） |
| `tools/test_langfix.cu`、`tools/check_langfix.py` | kernel 和參考公式的逐元素比對 |
| `results/leak210_basalt_base.json` | 不開修正，210 題的完整回答 |
| `results/leak210_basalt_fix.json` | 開修正，210 題的完整回答 |
