# Language correction for Basalt (Qwen4-35B-A3B)

[English](README.md) · [日本語](README.ja.md) · [繁體中文](README.zh-TW.md) · [한국어](README.ko.md) · [Deutsch](README.de.md)

The correction from the [main page](https://github.com/yi-sudo/qwen4-langfix) is ported from SGLang to the Qwen4 engine (`qwen4exp`) of [Basalt](https://github.com/jesdga95/basalt) v0.7.0. The method is the same, and so is the fitted file, now `langfix_v4.pt` (30 languages and a confidence gate). It is only converted to a format Basalt reads; nothing is refit. How the correction is built, why the model mixes languages and how to refit it for another model are on the main page.

## What this solves

When Qwen4-35B-A3B answers in a language other than English, it often slips in words from another script: Simplified Chinese inside Japanese, Korean, Thai or Traditional Chinese, and English words inside other languages. On Basalt, 109 of 210 answers leak with the correction off and about 20 of 210 with it on. Accuracy does not drop.

**v4 (2026-12-07)** fixes a side effect reported in [issue #2 of the main repo](https://github.com/yi-sudo/qwen4-langfix/issues/2): Hungarian, which was not one of the probe's 24 languages, lost accents more often with the correction on. v4 adds Hungarian, Czech, Slovak, Romanian, Finnish and Croatian to the probe. It also softens the correction when the probe is unsure which language it sees. Thanks to k3dani for the report. The details and the SGLang numbers are on the main page.

## Results

Same machine, model pack and prompts. "Published" is the v3c run behind the previous version of this page. The other columns were run on 2026-12-07 with the v4 build of the patch: v3c uses the old file (version 1, no gate) and v4 the new one.

| Test | Off (published) | v3c (published) | v3c | **v4** |
|---|---|---|---|---|
| **Leaks** (7 languages × 30, lower is better) | **109/210** | 18/210 | 22/210 | **21/210** |
| GSM8K (first 200, greedy) | 194 | 193 | — | — |
| HumanEval (164, thinking off) | 151 | 153 | — | — |

GSM8K and HumanEval were not re-run on Basalt for v4. On SGLang, v4 scores 196 on GSM8K, the same as v3c.

Leaks by language:

| Language | Off (published) | v3c (published) | v3c | **v4** | Typical leak with the correction off |
|---|---|---|---|---|---|
| German | 3/30 | 0/30 | 0/30 | **0/30** | Simplified Chinese |
| Spanish | 1/30 | 0/30 | 0/30 | **0/30** | Han characters |
| Japanese | 21/30 | 1/30 | 1/30 | **1/30** | Simplified Chinese, English words |
| Traditional Chinese | 24/30 | 2/30 | 1/30 | **1/30** | Simplified Chinese |
| Thai | 26/30 | 13/30 | 16/30 | **17/30** | Simplified Chinese, English words, Cyrillic |
| Korean | 24/30 | 1/30 | 2/30 | **1/30** | Simplified Chinese |
| Russian | 10/30 | 1/30 | 2/30 | **1/30** | English words |

### Hungarian and the added languages

The same test as on the main page ([`scripts/accent_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/accent_eval.py), scored with `score_accents.py`): k3dani's 12 Hungarian business prompts × 10, and the same 12 tasks in five more languages × 3. "Collapsed" means an answer whose share of accented letters is below 40 % of the language's normal share.

| Test | Off | **v4** |
|---|---|---|
| Hungarian, 120 answers: Han / unknown words per 1000 / accented share / collapsed | 30 / 21.1 / 0.123 / 1 | **1 / 21.9 / 0.125 / 1** |
| Czech / Slovak / Romanian / Finnish / Croatian, 36 each: accented share | 0.147 / 0.108 / 0.062 / 0.048 / 0.031 | **0.147 / 0.081 / 0.061 / 0.048 / 0.030** |
| Answers with another script, those five languages | 29 / 180 | **0 / 180** |
| Tamil (not in the probe), 12: share of Tamil script | 0.99 | **0.99** |

On Basalt, 2 of 360 answers end in a repetition loop with the correction off and 2 with v4 (`application application …`, `further further …`). The collapsed answer in each column is one of these loops, not a loss of accents. The SGLang runs of the same prompts have none, so this looks like a Basalt sampling issue unrelated to the correction. Slovak's lower v4 share (0.081) comes from one such loop; without it the share is 0.109.

### Speed

Tokens per second, median of 3 rounds. Another model shares the GPU; it had no running or waiting requests at the start of each round. Output lengths differ between runs, so differences within about 5 % are noise.

| Case | Off | v3c | **v4** |
|---|---|---|---|
| Code, single request | 595 | 627 | **624** |
| Code, 10 concurrent (total) | 2,024 | 2,066 | **2,101** |
| Chat, single request | 415 | 422 | **399** |
| Chat, 10 concurrent (total) | 1,290 | 1,239 | **1,307** |

The previous version of this page reported concurrent chat 8.4 % slower with v3c (median of 7 rounds). This time v3c was 4 % slower and v4 1 % faster, so the cost is within a few percent and hard to separate from run-to-run variation. Code is not affected.

## How it works

- **Where:** the input of the output head, that is the final hyper-connection read `mixed` after its norm (2048 wide).
- **What:** every logits row gets the correction before any sampling step: penalties, logit_bias, temperature, top-k/top-p and grammar. Speculative-decoding verify rows get it too.

  ```
  p = softmax(D·h + b)
  g = clamp((max p − t0) / (t1 − t0), 0, 1)                 # version 2 files; version 1: g = 1
  logits[v] += β · (g · A[v]·p + (1 − g) · agreed[v])
  ```

  `agreed[v]` is the mildest penalty `A[v][k]` among the plausible languages, `p_k ≥ min(ρ, max p)`. It is 0 for a script that no language in the file uses. The v4 file has `t0 = 0.90`, `t1 = 0.99` and `ρ = 0.1`.
- **Switch:** the environment variable `BASALT_LANGFIX=<file>`. When it is unset, nothing is loaded, no kernel runs and the output is bitwise identical to stock Basalt.
- **Cost:**
  - Two kernels, both capturable in a CUDA graph.
  - 28.7 MiB of tables on the GPU for v4, 22.9 MiB for v3c.
  - One extra 248,320 × 30 product `A·p` per row, plus the agreed term on rows where the probe is unsure.
- **Debug:** `BASALT_LANGFIX_STATS=<file>` counts which language each row is classified as and rewrites the file about twice a second.

## Use it

1. Apply `langfix.patch` to Basalt v0.7.0 (`bf55f01d`) and build as usual:

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. Use the included `langfix.bin`. It is [`langfix_v4.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v4.pt) from the main repo, converted. To convert it yourself, for example after refitting:

   ```bash
   python tools/convert_langfix.py langfix_v4.pt langfix.bin
   ```

   A file with a gate is written as format version 2. A file without one, such as `langfix_v3c.pt`, is written as version 1. The new build reads both and runs version 1 files without the gate, exactly as before. Builds from before this version reject version 2 files.

3. Start with the environment variable set:

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   The startup log confirms it is loaded:

   ```
   basalt langfix: loaded langfix.bin: 30 languages, n_embd 2048, vocab 248320, beta 1.000, gate 0.900..0.990 rho 0.100
   ```

### Check the kernel

`tools/test_langfix.cu` runs `langfix_apply` on random rows. `tools/check_langfix.py` compares the result element by element with the PyTorch reference, which is the SGLang formula, gate included. The second argument of `test_langfix` scales the rows from flat to peaked, so that rows fall below, inside and above the gate's ramp:

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 24 40
python tools/check_langfix.py test_langfix.out langfix_v4.pt
```

Results on our GPU:

| File | Rows | Max abs. error |
|---|---|---|
| v4, `./test_langfix 24 10` (all rows gate 0 or 1) | 24 | 9.2e-7 |
| v4, `./test_langfix 24 40` (gate 0, 0.43–0.91 and 1) | 24 | 1.7e-5 |
| v3c (version 1), `./test_langfix 13` | 13 | 7.6e-7 |

## Test setup

- **Engine:** Basalt v0.7.0 with this patch.
- **GPU:** one RTX PRO 6000 Blackwell (96 GB).
- **Model pack:** the official `Qwen4-35B-A3B-NVFP4.basalt`.
- **Run settings, published runs:**
  - All experts resident on the GPU, int8 KV.
  - 10 slots with 64K context each.
  - MTP speculative decoding, up to 8 draft tokens.
- **Run settings, 2026-12-07 runs:**
  - The same, but with 32K context per slot.
  - A second model was serving on the same GPU.
- **Sampling for the leak test and GSM8K:** the same as the SGLang runs on the main page, thinking off, temperature 0.7, top_p 0.8, top_k 20. The scripts are [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py) and [`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py).
- **Raw outputs:** every answer is in `results/`.

The 109/210 baseline is higher than SGLang's 85/210. The two runs differ in KV precision (int8 vs FP4), speculative decoding and engine numerics, so compare off vs on within one engine, not absolute numbers across engines.

## Limits

- **Thai improves least.** 16–17 of 30 Thai answers still leak, mostly English words such as `sheet` or `rather than`. The floor for lowercase English is kept so that loanwords survive, which leaves some Latin-script leaks. The SGLang version has the same limit.
- **Qwen4 only.** Only the `qwen4exp` model code is patched. Other models' code paths in Basalt are untouched.
- **The file is not refit.** It reuses the probe fitted on SGLang hidden states. The two engines' hidden states are close enough that it works about as well.

## Also tried: the looped adapter (Looped Qwen4)

We also tested the community [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) adapter on Basalt, which runs the middle 16 layers three times. It **does not reduce language mixing**: 104/210 with the correction off, about the same as 109/210 without the loop.

GSM8K (194) and HumanEval (150) did not change either. On LiveCodeBench, 49 problems in, the looped model solved 29 and the plain model 27, which is within run-to-run noise. The loop also costs roughly half the speed, so we did not adopt it.

## Files

| Path | What |
|---|---|
| `langfix.bin` | the correction in Basalt's format, version 2 (30 languages and the gate, 30 MB), converted from `langfix_v4.pt` |
| `langfix_v3c.bin` | the previous file, version 1 (24 languages, no gate, 24 MB), converted from `langfix_v3c.pt` |
| `langfix.patch` | the change to Basalt v0.7.0: 7 files, about 340 lines |
| `tools/convert_langfix.py` | converts a `langfix_*.pt` into the `langfix.bin` Basalt reads (format in its header comment) |
| `tools/test_langfix.cu`, `tools/check_langfix.py` | element-by-element check of the kernel against the reference formula |
| `results/leak210_basalt_base.json`, `results/leak210_basalt_fix.json` | all 210 answers of the published runs, correction off and on (v3c) |
| `results/v4/` | 2026-12-07 runs: `leak210_basalt_*` (v4, v3c re-run), `accent_basalt_*` (Hungarian and the added languages, off and v4), `speed_basalt_*` |
