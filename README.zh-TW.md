# Basalt 版語言修正（Qwen4-35B-A3B）

[English](README.md) · [日本語](README.ja.md) · [繁體中文](README.zh-TW.md) · [한국어](README.ko.md) · [Deutsch](README.de.md)

這份修正原本只能用在 SGLang，現在移植到 [Basalt](https://github.com/jesdga95/basalt) v0.7.0 的 Qwen4 引擎（`qwen4exp`）上。修正方式和[主頁](https://github.com/yi-sudo/qwen4-langfix/blob/main/README.zh-TW.md)說明的完全一樣，用的也是同一份修正檔，現在是 `langfix_v4.pt`（30 種語言，加上把握程度門檻），只轉成 Basalt 讀得懂的格式，沒有重新訓練。修正怎麼建立、模型為什麼會夾雜、怎麼幫其他模型重做，都寫在主頁。

## 解決了什麼問題

Qwen4-35B-A3B 用非英文回答時，常會冒出別種語言的字：日文、韓文、泰文、繁中裡夾雜簡體字，或夾雜英文單字。在 Basalt 上，不開修正時 210 題裡有 109 題夾雜，開了修正降到 20 題左右，聰明程度沒有下降。

**v4（2026-12-07）** 修正了[主 repo issue #2](https://github.com/yi-sudo/qwen4-langfix/issues/2) 回報的副作用：匈牙利文不在探針原本的 24 種語言裡，開修正後重音符號比較容易消失。v4 的探針加入匈牙利、捷克、斯洛伐克、羅馬尼亞、芬蘭、克羅埃西亞文；探針沒把握時，修正也會跟著放輕。謝謝 k3dani 的回報。細節和 SGLang 的數據在主頁。

## 成效

同一台機器、同一份模型檔、同一批題目。「已發佈」是這一頁上一版的 v3c 數據；其他欄是 2026-12-07 用 v4 版 patch 跑的：v3c 欄用舊檔（第 1 版格式，沒有門檻），v4 欄用新檔。

| 項目 | 不開修正（已發佈） | v3c（已發佈） | v3c | **v4** |
|---|---|---|---|---|
| **語言夾雜**（7 種語言 × 30 題，越少越好） | **109/210** | 18/210 | 22/210 | **21/210** |
| GSM8K（前 200 題，greedy） | 194 | 193 | — | — |
| HumanEval（164 題，不開思考） | 151 | 153 | — | — |

v4 沒有在 Basalt 上重跑 GSM8K 和 HumanEval；在 SGLang 上 v4 的 GSM8K 是 196，和 v3c 相同。

各語言的夾雜題數：

| 語言 | 不開修正（已發佈） | v3c（已發佈） | v3c | **v4** | 不開修正時常見的夾雜 |
|---|---|---|---|---|---|
| 德文 | 3/30 | 0/30 | 0/30 | **0/30** | 简体字 |
| 西班牙文 | 1/30 | 0/30 | 0/30 | **0/30** | 漢字 |
| 日文 | 21/30 | 1/30 | 1/30 | **1/30** | 简体字、英文單字 |
| 繁體中文 | 24/30 | 2/30 | 1/30 | **1/30** | 简体字 |
| 泰文 | 26/30 | 13/30 | 16/30 | **17/30** | 简体字、英文單字、西里爾字母 |
| 韓文 | 24/30 | 1/30 | 2/30 | **1/30** | 简体字 |
| 俄文 | 10/30 | 1/30 | 2/30 | **1/30** | 英文單字 |

### 匈牙利文和新加入的語言

和主頁相同的測試（[`scripts/accent_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/accent_eval.py) 產生、`score_accents.py` 評分）：k3dani 的 12 題匈牙利文商務寫作各 10 次，同樣 12 個任務的另外五種語言版各 3 次。「崩掉」指重音字母比例低於該語言正常值 40% 的回答。

| 測試 | 不開修正 | **v4** |
|---|---|---|
| 匈牙利文 120 篇：漢字 / 每千字不認得的字 / 重音比例 / 崩掉 | 30 / 21.1 / 0.123 / 1 | **1 / 21.9 / 0.125 / 1** |
| 捷克 / 斯洛伐克 / 羅馬尼亞 / 芬蘭 / 克羅埃西亞文各 36 篇：重音比例 | 0.147 / 0.108 / 0.062 / 0.048 / 0.031 | **0.147 / 0.081 / 0.061 / 0.048 / 0.030** |
| 以上五種語言，夾雜其他文字的篇數 | 29 / 180 | **0 / 180** |
| 泰米爾文（不在探針裡）12 篇：泰米爾字比例 | 0.99 | **0.99** |

在 Basalt 上，360 篇裡不開修正和 v4 各有 2 篇最後陷入重複迴圈（`application application …`、`further further …`）。兩欄各 1 篇的「崩掉」都是這種迴圈，不是掉重音。同一批題目在 SGLang 上沒有出現，看起來是 Basalt 取樣的問題，和修正無關。v4 斯洛伐克文的比例較低（0.081）也是因為其中一篇迴圈，扣掉後是 0.109。

### 速度

每秒 token 數，3 輪取中位數。同一張卡上還有另一個模型在服務，每輪開始前確認它沒有執行中或排隊的請求。每次輸出長度不同，5% 以內的差異屬於誤差。

| 情境 | 不開修正 | v3c | **v4** |
|---|---|---|---|
| 程式題，單一請求 | 595 | 627 | **624** |
| 程式題，10 個同時（合計） | 2,024 | 2,066 | **2,101** |
| 聊天，單一請求 | 415 | 422 | **399** |
| 聊天，10 個同時（合計） | 1,290 | 1,239 | **1,307** |

這一頁上一版說 v3c 在多人聊天時慢 8.4%（7 輪中位數）；這次 v3c 慢 4%、v4 快 1%。成本在幾個百分點以內，很難和每次跑的波動分開。程式題不受影響。

## 運作方式

- **作用位置：** 輸出頭（output head）的輸入，也就是最後一次 hyper-connection 讀出並做完 norm 的 `mixed`（寬 2048）。
- **公式：** 每一列 logits 都在任何取樣步驟之前套用修正。取樣步驟包括 penalty、logit_bias、temperature、top-k/top-p、grammar。投機解碼驗證的每一列也一樣套用。

  ```
  p = softmax(D·h + b)
  g = clamp((max p − t0) / (t1 − t0), 0, 1)                 # 第 2 版格式才有；第 1 版 g = 1
  logits[v] += β · (g · A[v]·p + (1 − g) · agreed[v])
  ```

  `agreed[v]` 是「可能的語言」（`p_k ≥ min(ρ, max p)`）裡最輕的懲罰 `A[v][k]`；修正檔裡沒有任何語言使用的文字則是 0。v4 的參數是 `t0 = 0.90`、`t1 = 0.99`、`ρ = 0.1`。
- **開關：** 環境變數 `BASALT_LANGFIX=修正檔路徑`。沒設定時什麼都不載入、不跑任何 kernel，輸出和原版逐位元相同。
- **成本：**
  - 兩個 kernel，可以錄進 CUDA graph。
  - 修正表在 GPU 上占 28.7 MiB（v3c 是 22.9 MiB）。
  - 每次多算一個 248,320 × 30 的 A·p；探針沒把握的列再多算 agreed。
- **除錯用：** `BASALT_LANGFIX_STATS=檔案` 會統計每一列被判成哪個語言，每秒寫出約兩次。

## 使用方式

1. 把 `langfix.patch` 套到 Basalt v0.7.0（`bf55f01d`），照平常方式編譯：

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. 直接用 repo 裡的 `langfix.bin`，它就是原 repo 的 [`langfix_v4.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v4.pt) 轉出來的。要自己轉，例如重新訓練之後：

   ```bash
   python tools/convert_langfix.py langfix_v4.pt langfix.bin
   ```

   有門檻參數的修正檔會寫成第 2 版格式；沒有的（例如 `langfix_v3c.pt`）寫成第 1 版。新版 patch 兩種都讀，第 1 版照舊不套門檻；舊版 patch 讀到第 2 版會拒絕載入。

3. 啟動時加上環境變數：

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   啟動 log 出現下面這行，就代表修正有載入：

   ```
   basalt langfix: loaded langfix.bin: 30 languages, n_embd 2048, vocab 248320, beta 1.000, gate 0.900..0.990 rho 0.100
   ```

### 驗證 kernel

`tools/test_langfix.cu` 用隨機的 h 跑 `langfix_apply`，再用 `tools/check_langfix.py` 和 PyTorch 的參考公式（就是 SGLang 版的算法，含門檻）逐元素比對。`test_langfix` 的第二個參數會把各列從平均調到集中，讓門檻低於、介於、高於斜坡的列都測得到：

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 24 40
python tools/check_langfix.py test_langfix.out langfix_v4.pt
```

我們的 GPU 上的結果：

| 修正檔 | 列數 | 最大絕對誤差 |
|---|---|---|
| v4，`./test_langfix 24 10`（門檻都是 0 或 1） | 24 | 9.2e-7 |
| v4，`./test_langfix 24 40`（門檻 0、0.43~0.91、1） | 24 | 1.7e-5 |
| v3c（第 1 版），`./test_langfix 13` | 13 | 7.6e-7 |

## 測試環境

- **引擎：** Basalt v0.7.0 加上本 patch。
- **GPU：** 一張 RTX PRO 6000 Blackwell（96 GB）。
- **模型檔：** 官方的 `Qwen4-35B-A3B-NVFP4.basalt`。
- **執行設定（已發佈的數據）：**
  - 專家全部放在 GPU，KV 用 int8。
  - 10 個 slot，每個 context 64K。
  - MTP 投機解碼，最多 8 個草稿 token。
- **執行設定（2026-12-07 的數據）：** 同上，但每個 slot 的 context 是 32K，而且同一張卡上還有另一個模型。
- **語言夾雜和 GSM8K 的取樣設定：** 和主頁 SGLang 的測試相同，不開思考，temperature 0.7、top_p 0.8、top_k 20。測試腳本是 [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py)、[`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py)。
- **原始輸出：** 每一題的完整回答都在 `results/`。

不開修正的 109/210 比 SGLang 的 85/210 多。兩者的 KV 精度（int8 和 FP4）、投機解碼方式和引擎數值都不同，所以絕對數字不能直接比，只能比同一個引擎下開和關的差別。

## 限制

- **泰文改善有限：** 泰文還有 16~17/30 題夾雜，大多是泰文句子裡的英文單字，例如 `sheet`、`rather than`。修正目前留了英文小寫字的最低懲罰，讓外來語能保留，所以拉丁字母的夾雜只能減少一部分。主頁的 SGLang 版本也有同樣的限制。
- **只支援 Qwen4：** 只改了 `qwen4exp` 這個模型的程式，其他模型的程式路徑沒有加上。
- **修正檔沒有重新訓練：** 直接沿用 SGLang 上用隱藏狀態訓練的修正檔。兩個引擎的隱藏狀態數值很接近，所以效果差不多。

## 也試過：迴圈轉接器（Looped Qwen4）

我們也在 Basalt 上測了社群的 [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) 轉接器，讓中間 16 層重複跑 3 次。結果它**沒有改善語言夾雜**：不開修正是 104/210，和不用迴圈的 109/210 差不多。

GSM8K（194）和 HumanEval（150）也沒變；LiveCodeBench 跑了 49 題，迴圈版對 29 題、原版對 27 題，差距在隨機波動範圍內。迴圈版還會讓速度掉一半左右，所以我們沒有採用。

## 檔案

| 檔案 | 內容 |
|---|---|
| `langfix.bin` | Basalt 格式的修正檔，第 2 版（30 種語言加門檻，30 MB），由 `langfix_v4.pt` 轉出 |
| `langfix_v3c.bin` | 上一版修正檔，第 1 版（24 種語言、沒有門檻，24 MB），由 `langfix_v3c.pt` 轉出 |
| `langfix.patch` | Basalt v0.7.0 的修改，共 7 個檔案、約 340 行 |
| `tools/convert_langfix.py` | 把 `langfix_*.pt` 轉成 Basalt 讀的 `langfix.bin`（格式寫在檔頭註解） |
| `tools/test_langfix.cu`、`tools/check_langfix.py` | kernel 和參考公式的逐元素比對 |
| `results/leak210_basalt_base.json`、`results/leak210_basalt_fix.json` | 已發佈數據的 210 題完整回答，不開修正和開修正（v3c） |
| `results/v4/` | 2026-12-07 的結果：`leak210_basalt_*`（v4、v3c 重跑）、`accent_basalt_*`（匈牙利文和新語言，不開修正和 v4）、`speed_basalt_*` |
