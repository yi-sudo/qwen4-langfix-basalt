# Basalt용 언어 보정 (Qwen4-35B-A3B)

[English](README.md) · [日本語](README.ja.md) · [繁體中文](README.zh-TW.md) · [한국어](README.ko.md) · [Deutsch](README.de.md)

[메인 페이지](https://github.com/yi-sudo/qwen4-langfix/blob/main/README.ko.md)의 보정을 SGLang에서 [Basalt](https://github.com/jesdga95/basalt) v0.7.0의 Qwen4 엔진(`qwen4exp`)으로 이식했습니다. 방법은 같고, 피팅된 파일도 같으며 현재는 `langfix_v4.pt`(30개 언어와 확신도 게이트)입니다. Basalt가 읽는 형식으로 변환만 했을 뿐, 다시 피팅한 부분은 없습니다. 보정을 만드는 방법, 모델이 언어를 섞는 이유, 다른 모델용으로 다시 피팅하는 방법은 메인 페이지에 있습니다.

## 해결하는 문제

Qwen4-35B-A3B는 영어가 아닌 언어로 답할 때 다른 문자 체계의 단어를 끼워 넣는 경우가 많습니다. 일본어, 한국어, 태국어, 번체 중국어 속에 간체 중국어가 섞이고, 다른 언어 속에 영어 단어가 섞입니다. Basalt에서는 보정을 끄면 210개 답변 중 109개, 켜면 210개 중 약 20개가 누출됩니다. 정확도는 떨어지지 않습니다.

**v4 (2026-12-07)** 는 [메인 저장소의 issue #2](https://github.com/yi-sudo/qwen4-langfix/issues/2)에서 보고된 부작용을 수정합니다. 프로브의 24개 언어에 없던 헝가리어가 보정을 켰을 때 악센트를 더 자주 잃었습니다. v4는 프로브에 헝가리어, 체코어, 슬로바키아어, 루마니아어, 핀란드어, 크로아티아어를 추가했습니다. 또한 프로브가 지금 어느 언어인지 확신하지 못할 때는 보정을 약하게 합니다. 보고해 주신 k3dani에게 감사드립니다. 자세한 내용과 SGLang 수치는 메인 페이지에 있습니다.

## 결과

같은 머신, 모델 팩, 프롬프트를 사용했습니다. "공개판"은 이 페이지의 이전 버전에 실린 v3c 실행 결과입니다. 나머지 열은 2026-12-07에 v4 빌드의 패치로 실행했으며, v3c는 이전 파일(버전 1, 게이트 없음), v4는 새 파일을 사용했습니다.

| 테스트 | 끔 (공개판) | v3c (공개판) | v3c | **v4** |
|---|---|---|---|---|
| **누출** (7개 언어 × 30, 낮을수록 좋음) | **109/210** | 18/210 | 22/210 | **21/210** |
| GSM8K (처음 200문항, greedy) | 194 | 193 | — | — |
| HumanEval (164문항, thinking 끔) | 151 | 153 | — | — |

GSM8K와 HumanEval은 v4로 Basalt에서 다시 실행하지 않았습니다. SGLang에서 v4는 GSM8K 196점으로, v3c와 같습니다.

언어별 누출:

| 언어 | 끔 (공개판) | v3c (공개판) | v3c | **v4** | 보정을 껐을 때의 전형적인 누출 |
|---|---|---|---|---|---|
| 독일어 | 3/30 | 0/30 | 0/30 | **0/30** | 간체 중국어 |
| 스페인어 | 1/30 | 0/30 | 0/30 | **0/30** | 한자 |
| 일본어 | 21/30 | 1/30 | 1/30 | **1/30** | 간체 중국어, 영어 단어 |
| 번체 중국어 | 24/30 | 2/30 | 1/30 | **1/30** | 간체 중국어 |
| 태국어 | 26/30 | 13/30 | 16/30 | **17/30** | 간체 중국어, 영어 단어, 키릴 문자 |
| 한국어 | 24/30 | 1/30 | 2/30 | **1/30** | 간체 중국어 |
| 러시아어 | 10/30 | 1/30 | 2/30 | **1/30** | 영어 단어 |

### 헝가리어와 추가한 언어

메인 페이지와 같은 테스트입니다([`scripts/accent_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/accent_eval.py), `score_accents.py`로 집계). k3dani의 헝가리어 비즈니스 프롬프트 12개 × 10, 그리고 같은 12개 과제를 다섯 개 언어로 × 3 실행했습니다. "붕괴"는 악센트 문자 비율이 그 언어의 정상값의 40 % 미만인 답변입니다.

| 테스트 | 끔 | **v4** |
|---|---|---|
| 헝가리어 답변 120개: 한자 / 1000단어당 모르는 단어 / 악센트 비율 / 붕괴 | 30 / 21.1 / 0.123 / 1 | **1 / 21.9 / 0.125 / 1** |
| 체코어 / 슬로바키아어 / 루마니아어 / 핀란드어 / 크로아티아어, 각 36개: 악센트 비율 | 0.147 / 0.108 / 0.062 / 0.048 / 0.031 | **0.147 / 0.081 / 0.061 / 0.048 / 0.030** |
| 다른 문자가 섞인 답변, 위 다섯 개 언어 | 29 / 180 | **0 / 180** |
| 타밀어(프로브 밖) 12개: 타밀 문자 비율 | 0.99 | **0.99** |

Basalt에서는 360개 답변 중 보정을 끄면 2개, v4에서도 2개가 반복 루프로 끝납니다(`application application …`, `further further …`). 각 열의 붕괴 답변은 이 루프 중 하나이며, 악센트를 잃은 것이 아닙니다. 같은 프롬프트를 SGLang에서 실행하면 루프가 없으므로, 보정과는 무관한 Basalt 샘플링 문제로 보입니다. 슬로바키아어의 v4 비율이 낮은 것(0.081)도 이런 루프 하나 때문이며, 이를 제외하면 비율은 0.109입니다.

### 속도

tokens/s, 3라운드 중앙값입니다. 다른 모델이 GPU를 함께 쓰고 있으며, 각 라운드 시작 시점에 그 모델에는 실행 중이거나 대기 중인 요청이 없었습니다. 실행마다 출력 길이가 다르므로 약 5 % 이내의 차이는 노이즈입니다.

| 경우 | 끔 | v3c | **v4** |
|---|---|---|---|
| 코드, 단일 요청 | 595 | 627 | **624** |
| 코드, 동시 10개 (합계) | 2,024 | 2,066 | **2,101** |
| 채팅, 단일 요청 | 415 | 422 | **399** |
| 채팅, 동시 10개 (합계) | 1,290 | 1,239 | **1,307** |

이 페이지의 이전 버전에서는 v3c에서 동시 채팅이 8.4 % 느리다고 보고했습니다(7라운드 중앙값). 이번에는 v3c가 4 % 느리고 v4가 1 % 빨랐으므로, 비용은 몇 퍼센트 이내이며 실행 간 편차와 구분하기 어렵습니다. 코드에는 영향이 없습니다.

## 동작 방식

- **위치:** 출력 헤드의 입력, 즉 마지막 hyper-connection이 norm을 거친 뒤 읽는 `mixed`(2048차원)입니다.
- **대상:** 모든 로짓 행은 어떤 샘플링 단계보다 먼저 보정을 받습니다. 페널티, logit_bias, temperature, top-k/top-p, grammar보다 앞입니다. 추측 디코딩의 검증 행도 보정을 받습니다.

  ```
  p = softmax(D·h + b)
  g = clamp((max p − t0) / (t1 − t0), 0, 1)                 # version 2 files; version 1: g = 1
  logits[v] += β · (g · A[v]·p + (1 − g) · agreed[v])
  ```

  `agreed[v]`는 후보 언어(`p_k ≥ min(ρ, max p)`) 중 가장 가벼운 페널티 `A[v][k]`입니다. 파일에 있는 어떤 언어도 쓰지 않는 문자 체계에는 0입니다. v4 파일의 값은 `t0 = 0.90`, `t1 = 0.99`, `ρ = 0.1`입니다.
- **스위치:** 환경 변수 `BASALT_LANGFIX=<file>`. 설정하지 않으면 아무것도 로드하지 않고 커널도 실행하지 않으며, 출력은 원본 Basalt와 비트 단위로 동일합니다.
- **비용:**
  - 커널 2개이며, 둘 다 CUDA graph에 캡처할 수 있습니다.
  - GPU 상의 테이블은 v4가 28.7 MiB, v3c가 22.9 MiB입니다.
  - 행마다 248,320 × 30 곱셈 `A·p`가 하나 추가되고, 프로브가 확신하지 못하는 행에서는 agreed 항이 더해집니다.
- **디버그:** `BASALT_LANGFIX_STATS=<file>`는 각 행이 어느 언어로 분류되었는지 세어 약 0.5초마다 파일을 다시 씁니다.

## 사용 방법

1. Basalt v0.7.0(`bf55f01d`)에 `langfix.patch`를 적용하고 평소대로 빌드합니다:

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. 포함된 `langfix.bin`을 사용합니다. 메인 저장소의 [`langfix_v4.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v4.pt)를 변환한 것입니다. 다시 피팅한 뒤 등 직접 변환하려면:

   ```bash
   python tools/convert_langfix.py langfix_v4.pt langfix.bin
   ```

   게이트가 있는 파일은 형식 버전 2로, `langfix_v3c.pt`처럼 게이트가 없는 파일은 버전 1로 기록됩니다. 새 빌드는 둘 다 읽으며, 버전 1 파일은 게이트 없이 이전과 똑같이 실행합니다. 이 버전 이전의 빌드는 버전 2 파일을 거부합니다.

3. 환경 변수를 설정하고 시작합니다:

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   시작 로그에서 로드되었는지 확인할 수 있습니다:

   ```
   basalt langfix: loaded langfix.bin: 30 languages, n_embd 2048, vocab 248320, beta 1.000, gate 0.900..0.990 rho 0.100
   ```

### 커널 확인

`tools/test_langfix.cu`는 무작위 행에 `langfix_apply`를 실행합니다. `tools/check_langfix.py`는 그 결과를 PyTorch 참조 구현(SGLang 수식, 게이트 포함)과 원소 단위로 비교합니다. `test_langfix`의 두 번째 인수는 행을 평탄한 분포에서 뾰족한 분포까지 스케일링하여, 행이 게이트 경사 구간의 아래, 안, 위에 고루 놓이도록 합니다:

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 24 40
python tools/check_langfix.py test_langfix.out langfix_v4.pt
```

저희 GPU에서의 결과:

| 파일 | 행 수 | 최대 절대 오차 |
|---|---|---|
| v4, `./test_langfix 24 10` (모든 행의 게이트가 0 또는 1) | 24 | 9.2e-7 |
| v4, `./test_langfix 24 40` (게이트 0, 0.43–0.91, 1) | 24 | 1.7e-5 |
| v3c (버전 1), `./test_langfix 13` | 13 | 7.6e-7 |

## 테스트 환경

- **엔진:** 이 패치를 적용한 Basalt v0.7.0.
- **GPU:** RTX PRO 6000 Blackwell (96 GB) 1장.
- **모델 팩:** 공식 `Qwen4-35B-A3B-NVFP4.basalt`.
- **실행 설정, 공개판 실행:**
  - 모든 전문가가 GPU에 상주, int8 KV.
  - 슬롯 10개, 각 64K 컨텍스트.
  - MTP 추측 디코딩, 최대 8개 draft 토큰.
- **실행 설정, 2026-12-07 실행:**
  - 위와 같지만 슬롯당 컨텍스트는 32K.
  - 같은 GPU에서 두 번째 모델이 서비스 중이었습니다.
- **누출 테스트와 GSM8K의 샘플링:** 메인 페이지의 SGLang 실행과 같으며, thinking 끔, temperature 0.7, top_p 0.8, top_k 20입니다. 스크립트는 [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py)와 [`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py)입니다.
- **원본 출력:** 모든 답변이 `results/`에 있습니다.

109/210이라는 기준선은 SGLang의 85/210보다 높습니다. 두 실행은 KV 정밀도(int8 vs FP4), 추측 디코딩, 엔진의 수치 처리가 다르므로, 엔진 간 절대 수치가 아니라 한 엔진 안에서 끔과 켬을 비교하시기 바랍니다.

## 한계

- **태국어의 개선 폭이 가장 작습니다.** 태국어 답변 30개 중 16–17개가 여전히 누출되며, 대부분 `sheet`나 `rather than` 같은 영어 단어입니다. 외래어가 살아남도록 소문자 영어의 하한을 유지했기 때문에 일부 라틴 문자 누출이 남습니다. SGLang 버전에도 같은 한계가 있습니다.
- **Qwen4 전용입니다.** `qwen4exp` 모델 코드만 패치했습니다. Basalt의 다른 모델 코드 경로는 건드리지 않았습니다.
- **파일은 다시 피팅하지 않았습니다.** SGLang 은닉 상태로 피팅한 프로브를 그대로 재사용합니다. 두 엔진의 은닉 상태가 충분히 가까워서 거의 같은 수준으로 동작합니다.

## 함께 시험한 것: 루프 어댑터 (Looped Qwen4)

커뮤니티의 [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) 어댑터도 Basalt에서 테스트했습니다. 중간 16개 레이어를 세 번 실행하는 방식입니다. 이 어댑터는 **언어 혼합을 줄이지 않습니다**. 보정을 끈 상태에서 104/210으로, 루프가 없을 때의 109/210과 거의 같습니다.

GSM8K(194)와 HumanEval(150)도 변하지 않았습니다. LiveCodeBench에서는 49문항까지 진행했을 때 루프 모델이 29문항, 일반 모델이 27문항을 풀었으며, 이는 실행 간 노이즈 범위 안입니다. 루프는 속도도 대략 절반으로 떨어뜨리므로 채택하지 않았습니다.

## 파일

| 경로 | 내용 |
|---|---|
| `langfix.bin` | Basalt 형식의 보정, 버전 2 (30개 언어와 게이트, 30 MB), `langfix_v4.pt`에서 변환 |
| `langfix_v3c.bin` | 이전 파일, 버전 1 (24개 언어, 게이트 없음, 24 MB), `langfix_v3c.pt`에서 변환 |
| `langfix.patch` | Basalt v0.7.0에 대한 변경: 파일 7개, 약 340줄 |
| `tools/convert_langfix.py` | `langfix_*.pt`를 Basalt가 읽는 `langfix.bin`으로 변환 (형식은 헤더 주석에 기재) |
| `tools/test_langfix.cu`, `tools/check_langfix.py` | 커널을 참조 수식과 원소 단위로 비교하는 검사 |
| `results/leak210_basalt_base.json`, `results/leak210_basalt_fix.json` | 공개판 실행의 답변 210개 전체, 보정 끔과 켬 (v3c) |
| `results/v4/` | 2026-12-07 실행: `leak210_basalt_*` (v4, v3c 재실행), `accent_basalt_*` (헝가리어와 추가한 언어, 끔과 v4), `speed_basalt_*` |
