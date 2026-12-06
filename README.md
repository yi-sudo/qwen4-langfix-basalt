# Language correction for Basalt (Qwen4-35B-A3B)

[English](README.md) · [繁體中文](README.zh-TW.md)

The correction from the [main page](https://github.com/yi-sudo/qwen4-langfix) is now ported from SGLang to the Qwen4 engine (`qwen4exp`) of [Basalt](https://github.com/jesdga95/basalt) v0.7.0. The method is the same and so is the fitted file, `langfix_v3c.pt`. It is only converted to a format Basalt reads; nothing is refit. How the correction is built, why the model mixes languages and how to refit it for another model are on the main page.

## What this solves

When Qwen4-35B-A3B answers in a language other than English, it often slips in words from another script: Simplified Chinese inside Japanese, Korean, Thai or Traditional Chinese, and English words inside other languages. On Basalt, 109 of 210 answers leak with the correction off and 18 of 210 with it on. Accuracy does not drop.

## Results

Same machine, model pack and prompts, correction off → on:

| Test | Off | On |
|---|---|---|
| **Leaks** (7 languages × 30, lower is better) | **109/210** | **18/210** |
| GSM8K (first 200, greedy) | 194 | 193 |
| HumanEval (164, thinking off) | 151 | 153 |

Leaks by language:

| Language | Off | On | Typical leak with the correction off |
|---|---|---|---|
| German | 3/30 | 0/30 | Simplified Chinese |
| Spanish | 1/30 | 0/30 | Han characters |
| Japanese | 21/30 | 1/30 | Simplified Chinese, English words |
| Traditional Chinese | 24/30 | 2/30 | Simplified Chinese |
| Thai | 26/30 | 13/30 | Simplified Chinese, English words, Cyrillic |
| Korean | 24/30 | 1/30 | Simplified Chinese |
| Russian | 10/30 | 1/30 | English words |

### Speed

On Basalt the cost is measurable: concurrent chat is about 8 % slower. Each figure is the median of 7 rounds, with no other requests on the GPU:

| Case | Off | On | Change |
|---|---|---|---|
| Code, single request | 606 tok/s | 613 tok/s | +1.1 % |
| Code, 10 concurrent (total) | 2,051 tok/s | 2,015 tok/s | −1.8 % |
| Chat, single request | 420 tok/s | 404 tok/s | −3.8 % |
| Chat, 10 concurrent (total) | 1,315 tok/s | 1,206 tok/s | **−8.4 %** |

Draft acceptance in speculative decoding is about the same (93.5 % and 92.8 %), so the slowdown does not come from there. The cause is not confirmed. One guess is that the correction rewrites multilingual chat output more often, which changes answer lengths.

## How it works

- **Where:** the input of the output head, that is the final hyper-connection read `mixed` after its norm (2048 wide).
- **What:** every logits row gets `p = softmax(D·h + b)`, `logits += β · A·p`, before any sampling step: penalties, logit_bias, temperature, top-k/top-p and grammar. Speculative-decoding verify rows get it too.
- **Switch:** the environment variable `BASALT_LANGFIX=<file>`. When it is unset, nothing is loaded, no kernel runs and the output is bitwise identical to stock Basalt.
- **Cost:**
  - Two kernels, both capturable in a CUDA graph.
  - 22.9 MiB of tables on the GPU.
  - One extra 248,320 × 24 product `A·p` per row.
- **Debug:** `BASALT_LANGFIX_STATS=<file>` counts which language each row is classified as and rewrites the file about twice a second.

## Use it

1. Apply `langfix.patch` to Basalt v0.7.0 (`bf55f01d`) and build as usual:

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. Use the included `langfix.bin`. It is [`langfix_v3c.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v3c.pt) from the main repo, converted. To convert it yourself, for example after refitting:

   ```bash
   python tools/convert_langfix.py langfix_v3c.pt langfix.bin
   ```

3. Start with the environment variable set:

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   The startup log confirms it is loaded:

   ```
   basalt langfix: loaded langfix.bin: 24 languages, n_embd 2048, vocab 248320, beta 1.000
   ```

### Check the kernel

`tools/test_langfix.cu` runs `langfix_apply` on random rows. `tools/check_langfix.py` compares the result element by element with the PyTorch reference, which is the SGLang formula:

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 13
python tools/check_langfix.py test_langfix.out langfix_v3c.pt
```

## Test setup

- **Engine:** Basalt v0.7.0 with this patch.
- **GPU:** one RTX PRO 6000 Blackwell (96 GB).
- **Model pack:** the official `Qwen4-35B-A3B-NVFP4.basalt`.
- **Run settings:**
  - All experts resident on the GPU, int8 KV.
  - 10 slots with 64K context each.
  - MTP speculative decoding, up to 8 draft tokens.
- **Sampling for the leak test and GSM8K:** the same as the SGLang runs on the main page, thinking off, temperature 0.7, top_p 0.8, top_k 20. The scripts are [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py) and [`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py).
- **Raw outputs:** every answer is in `results/leak210_basalt_base.json` and `results/leak210_basalt_fix.json`.

The 109/210 baseline is higher than SGLang's 85/210. The two runs differ in KV precision (int8 vs FP4), speculative decoding and engine numerics, so compare off vs on within one engine, not absolute numbers across engines.

## Limits

- **Thai improves least.** 13 of 30 Thai answers still leak, mostly English words such as `sheet` or `rather than`. The floor for lowercase English is kept so that loanwords survive, which leaves some Latin-script leaks. The SGLang version has the same limit.
- **Concurrent chat is about 8 % slower.** Code is barely affected; see the speed table.
- **Qwen4 only.** Only the `qwen4exp` model code is patched. Other models' code paths in Basalt are untouched.
- **The file is not refit.** It reuses the probe fitted on SGLang hidden states. The two engines' hidden states are close enough that it works about as well.

## Also tried: the looped adapter (Looped Qwen4)

We also tested the community [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) adapter on Basalt, which runs the middle 16 layers three times. It **does not reduce language mixing**: 104/210 with the correction off, about the same as 109/210 without the loop.

GSM8K (194) and HumanEval (150) did not change either. On LiveCodeBench, 49 problems in, the looped model solved 29 and the plain model 27, which is within run-to-run noise. The loop also costs roughly half the speed, so we did not adopt it.

## Files

| Path | What |
|---|---|
| `langfix.bin` | the correction in Basalt's format (24 languages, 24 MB), converted from `langfix_v3c.pt` |
| `langfix.patch` | the change to Basalt v0.7.0: 7 files, about 400 lines |
| `tools/convert_langfix.py` | converts `langfix_v3c.pt` into the `langfix.bin` Basalt reads (format in its header comment) |
| `tools/test_langfix.cu`, `tools/check_langfix.py` | element-by-element check of the kernel against the reference formula |
| `results/leak210_basalt_base.json` | all 210 answers, correction off |
| `results/leak210_basalt_fix.json` | all 210 answers, correction on |
