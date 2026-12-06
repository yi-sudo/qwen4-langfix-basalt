# Sprachkorrektur für Basalt (Qwen4-35B-A3B)

[English](README.md) · [日本語](README.ja.md) · [繁體中文](README.zh-TW.md) · [한국어](README.ko.md) · [Deutsch](README.de.md)

Die Korrektur von der [Hauptseite](https://github.com/yi-sudo/qwen4-langfix/blob/main/README.de.md) wurde von SGLang auf die Qwen4-Engine (`qwen4exp`) von [Basalt](https://github.com/jesdga95/basalt) v0.7.0 portiert. Die Methode ist dieselbe, ebenso die gefittete Datei, jetzt `langfix_v4.pt` (30 Sprachen und ein Konfidenz-Gate). Sie wird nur in ein Format konvertiert, das Basalt liest; neu gefittet wird nichts. Wie die Korrektur aufgebaut ist, warum das Modell Sprachen mischt und wie man sie für ein anderes Modell neu fittet, steht auf der Hauptseite.

## Welches Problem das löst

Wenn Qwen4-35B-A3B in einer anderen Sprache als Englisch antwortet, streut es oft Wörter aus einem anderen Schriftsystem ein: vereinfachtes Chinesisch in japanischen, koreanischen, thailändischen oder traditionell-chinesischen Text und englische Wörter in andere Sprachen. Auf Basalt leaken 109 von 210 Antworten mit ausgeschalteter Korrektur und etwa 20 von 210 mit eingeschalteter. Die Genauigkeit sinkt nicht.

**v4 (2026-12-07)** behebt einen Nebeneffekt, der in [Issue #2 des Haupt-Repos](https://github.com/yi-sudo/qwen4-langfix/issues/2) gemeldet wurde: Ungarisch, das nicht unter den 24 Sprachen der Probe war, verlor mit eingeschalteter Korrektur häufiger seine Akzente. v4 nimmt Ungarisch, Tschechisch, Slowakisch, Rumänisch, Finnisch und Kroatisch in die Probe auf. Außerdem schwächt es die Korrektur ab, wenn die Probe unsicher ist, welche Sprache sie sieht. Danke an k3dani für den Bericht. Die Details und die SGLang-Zahlen stehen auf der Hauptseite.

## Ergebnisse

Gleiche Maschine, gleiches Modellpaket, gleiche Prompts. „Veröffentlicht“ ist der v3c-Lauf, auf dem die vorige Version dieser Seite beruht. Die übrigen Spalten wurden am 2026-12-07 mit dem v4-Build des Patches gemessen: v3c nutzt die alte Datei (Version 1, ohne Gate), v4 die neue.

| Test | Aus (veröffentlicht) | v3c (veröffentlicht) | v3c | **v4** |
|---|---|---|---|---|
| **Leaks** (7 Sprachen × 30, weniger ist besser) | **109/210** | 18/210 | 22/210 | **21/210** |
| GSM8K (erste 200, greedy) | 194 | 193 | — | — |
| HumanEval (164, Thinking aus) | 151 | 153 | — | — |

GSM8K und HumanEval wurden für v4 nicht erneut auf Basalt gemessen. Auf SGLang erreicht v4 bei GSM8K 196, genauso viel wie v3c.

Leaks nach Sprache:

| Sprache | Aus (veröffentlicht) | v3c (veröffentlicht) | v3c | **v4** | Typischer Leak ohne Korrektur |
|---|---|---|---|---|---|
| Deutsch | 3/30 | 0/30 | 0/30 | **0/30** | Vereinfachtes Chinesisch |
| Spanisch | 1/30 | 0/30 | 0/30 | **0/30** | Han-Zeichen |
| Japanisch | 21/30 | 1/30 | 1/30 | **1/30** | Vereinfachtes Chinesisch, englische Wörter |
| Traditionelles Chinesisch | 24/30 | 2/30 | 1/30 | **1/30** | Vereinfachtes Chinesisch |
| Thai | 26/30 | 13/30 | 16/30 | **17/30** | Vereinfachtes Chinesisch, englische Wörter, Kyrillisch |
| Koreanisch | 24/30 | 1/30 | 2/30 | **1/30** | Vereinfachtes Chinesisch |
| Russisch | 10/30 | 1/30 | 2/30 | **1/30** | Englische Wörter |

### Ungarisch und die neuen Sprachen

Derselbe Test wie auf der Hauptseite ([`scripts/accent_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/accent_eval.py), ausgewertet mit `score_accents.py`): k3danis 12 ungarische Geschäfts-Prompts × 10 und dieselben 12 Aufgaben in fünf weiteren Sprachen × 3. „Kollabiert“ heißt: eine Antwort, deren Anteil akzentuierter Buchstaben unter 40 % des normalen Werts der Sprache liegt.

| Test | Aus | **v4** |
|---|---|---|
| Ungarisch, 120 Antworten: Han / unbekannte Wörter pro 1000 / Akzentanteil / kollabiert | 30 / 21.1 / 0.123 / 1 | **1 / 21.9 / 0.125 / 1** |
| Tschechisch / Slowakisch / Rumänisch / Finnisch / Kroatisch, je 36: Akzentanteil | 0.147 / 0.108 / 0.062 / 0.048 / 0.031 | **0.147 / 0.081 / 0.061 / 0.048 / 0.030** |
| Antworten mit fremder Schrift, diese fünf Sprachen | 29 / 180 | **0 / 180** |
| Tamil (nicht in der Probe), 12: Anteil tamilischer Schrift | 0.99 | **0.99** |

Auf Basalt enden 2 von 360 Antworten mit ausgeschalteter Korrektur in einer Wiederholungsschleife und 2 mit v4 (`application application …`, `further further …`). Die kollabierte Antwort in jeder Spalte ist eine dieser Schleifen, kein Akzentverlust. Die SGLang-Läufe mit denselben Prompts haben keine; das sieht also nach einem Sampling-Problem in Basalt aus, das nichts mit der Korrektur zu tun hat. Der niedrigere v4-Anteil bei Slowakisch (0.081) kommt von einer solchen Schleife; ohne sie liegt der Anteil bei 0.109.

### Geschwindigkeit

Tokens pro Sekunde, Median aus 3 Runden. Ein anderes Modell teilt sich die GPU; zu Beginn jeder Runde hatte es keine laufenden oder wartenden Anfragen. Die Ausgabelängen unterscheiden sich zwischen den Läufen, Unterschiede bis etwa 5 % sind also Rauschen.

| Fall | Aus | v3c | **v4** |
|---|---|---|---|
| Code, einzelne Anfrage | 595 | 627 | **624** |
| Code, 10 parallel (gesamt) | 2,024 | 2,066 | **2,101** |
| Chat, einzelne Anfrage | 415 | 422 | **399** |
| Chat, 10 parallel (gesamt) | 1,290 | 1,239 | **1,307** |

Die vorige Version dieser Seite meldete parallelen Chat mit v3c als 8.4 % langsamer (Median aus 7 Runden). Diesmal war v3c 4 % langsamer und v4 1 % schneller; die Kosten liegen also bei wenigen Prozent und lassen sich kaum von der Streuung zwischen Läufen trennen. Code ist nicht betroffen.

## Funktionsweise

- **Wo:** die Eingabe des Output-Heads, also der finale Hyper-Connection-Read `mixed` nach seiner Norm (2048 breit).
- **Was:** Jede Logits-Zeile bekommt die Korrektur vor jedem Sampling-Schritt: Penalties, logit_bias, Temperatur, top-k/top-p und Grammatik. Auch die Verify-Zeilen des Speculative Decoding bekommen sie.

  ```
  p = softmax(D·h + b)
  g = clamp((max p − t0) / (t1 − t0), 0, 1)                 # version 2 files; version 1: g = 1
  logits[v] += β · (g · A[v]·p + (1 − g) · agreed[v])
  ```

  `agreed[v]` ist die mildeste Penalty `A[v][k]` unter den plausiblen Sprachen, `p_k ≥ min(ρ, max p)`. Für eine Schrift, die keine Sprache der Datei nutzt, ist sie 0. Die v4-Datei hat `t0 = 0.90`, `t1 = 0.99` und `ρ = 0.1`.
- **Schalter:** die Umgebungsvariable `BASALT_LANGFIX=<file>`. Ist sie nicht gesetzt, wird nichts geladen, kein Kernel läuft und die Ausgabe ist bitgenau identisch mit dem unveränderten Basalt.
- **Kosten:**
  - Zwei Kernels, beide in einem CUDA-Graph erfassbar.
  - 28.7 MiB Tabellen auf der GPU für v4, 22.9 MiB für v3c.
  - Pro Zeile ein zusätzliches 248,320 × 30-Produkt `A·p`, dazu der agreed-Term auf Zeilen, bei denen die Probe unsicher ist.
- **Debug:** `BASALT_LANGFIX_STATS=<file>` zählt, als welche Sprache jede Zeile klassifiziert wird, und schreibt die Datei etwa zweimal pro Sekunde neu.

## Verwendung

1. `langfix.patch` auf Basalt v0.7.0 (`bf55f01d`) anwenden und wie gewohnt bauen:

   ```bash
   cd basalt && git checkout v0.7.0 && git apply /path/to/langfix.patch
   ```

2. Die mitgelieferte `langfix.bin` verwenden. Sie ist [`langfix_v4.pt`](https://github.com/yi-sudo/qwen4-langfix/blob/main/langfix_v4.pt) aus dem Haupt-Repo, konvertiert. Zum selbst Konvertieren, etwa nach einem Neu-Fitting:

   ```bash
   python tools/convert_langfix.py langfix_v4.pt langfix.bin
   ```

   Eine Datei mit Gate wird als Formatversion 2 geschrieben. Eine Datei ohne Gate, etwa `langfix_v3c.pt`, wird als Version 1 geschrieben. Der neue Build liest beide und führt Dateien der Version 1 ohne Gate aus, genau wie bisher. Builds von vor dieser Version lehnen Dateien der Version 2 ab.

3. Mit gesetzter Umgebungsvariable starten:

   ```bash
   BASALT_LANGFIX=/path/to/langfix.bin bin/basalt serve Qwen4-35B-A3B-NVFP4.basalt ...
   ```

   Das Startup-Log bestätigt, dass sie geladen ist:

   ```
   basalt langfix: loaded langfix.bin: 30 languages, n_embd 2048, vocab 248320, beta 1.000, gate 0.900..0.990 rho 0.100
   ```

### Kernel prüfen

`tools/test_langfix.cu` führt `langfix_apply` auf zufälligen Zeilen aus. `tools/check_langfix.py` vergleicht das Ergebnis Element für Element mit der PyTorch-Referenz, also der SGLang-Formel einschließlich Gate. Das zweite Argument von `test_langfix` skaliert die Zeilen von flach bis spitz, sodass Zeilen unterhalb, innerhalb und oberhalb der Rampe des Gates liegen:

```bash
nvcc -std=c++20 -I include tools/test_langfix.cu src/models/qwen4exp/kernels/langfix.cu -o test_langfix
BASALT_LANGFIX=langfix.bin ./test_langfix 24 40
python tools/check_langfix.py test_langfix.out langfix_v4.pt
```

Ergebnisse auf unserer GPU:

| Datei | Zeilen | Max. abs. Fehler |
|---|---|---|
| v4, `./test_langfix 24 10` (alle Zeilen Gate 0 oder 1) | 24 | 9.2e-7 |
| v4, `./test_langfix 24 40` (Gate 0, 0.43–0.91 und 1) | 24 | 1.7e-5 |
| v3c (Version 1), `./test_langfix 13` | 13 | 7.6e-7 |

## Testaufbau

- **Engine:** Basalt v0.7.0 mit diesem Patch.
- **GPU:** eine RTX PRO 6000 Blackwell (96 GB).
- **Modellpaket:** das offizielle `Qwen4-35B-A3B-NVFP4.basalt`.
- **Laufeinstellungen, veröffentlichte Läufe:**
  - Alle Experts resident auf der GPU, int8-KV.
  - 10 Slots mit je 64K Kontext.
  - MTP Speculative Decoding, bis zu 8 Draft-Tokens.
- **Laufeinstellungen, Läufe vom 2026-12-07:**
  - Dasselbe, aber mit 32K Kontext pro Slot.
  - Ein zweites Modell lief auf derselben GPU.
- **Sampling für den Leak-Test und GSM8K:** wie bei den SGLang-Läufen auf der Hauptseite, Thinking aus, Temperatur 0.7, top_p 0.8, top_k 20. Die Skripte sind [`scripts/leak_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/leak_eval.py) und [`scripts/gsm_eval.py`](https://github.com/yi-sudo/qwen4-langfix/blob/main/scripts/gsm_eval.py).
- **Rohausgaben:** alle Antworten liegen in `results/`.

Die Baseline von 109/210 liegt über den 85/210 von SGLang. Die beiden Läufe unterscheiden sich in KV-Präzision (int8 vs. FP4), Speculative Decoding und Engine-Numerik; zu vergleichen ist also aus gegen an innerhalb einer Engine, nicht absolute Zahlen über Engines hinweg.

## Einschränkungen

- **Thai verbessert sich am wenigsten.** 16–17 von 30 thailändischen Antworten leaken weiterhin, meist mit englischen Wörtern wie `sheet` oder `rather than`. Die Untergrenze für kleingeschriebenes Englisch bleibt bestehen, damit Lehnwörter erhalten bleiben; dadurch bleiben einige Leaks in lateinischer Schrift übrig. Die SGLang-Version hat dieselbe Einschränkung.
- **Nur Qwen4.** Nur der Modellcode `qwen4exp` ist gepatcht. Die Codepfade anderer Modelle in Basalt bleiben unberührt.
- **Die Datei wird nicht neu gefittet.** Sie verwendet die Probe weiter, die auf SGLang-Hidden-States gefittet wurde. Die Hidden States der beiden Engines liegen nah genug beieinander, dass sie etwa gleich gut funktioniert.

## Ebenfalls getestet: der Looped-Adapter (Looped Qwen4)

Wir haben auch den Community-Adapter [Looped-Qwen4-35B-A3B](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B) auf Basalt getestet, der die mittleren 16 Schichten dreimal durchläuft. Er **verringert die Sprachmischung nicht**: 104/210 mit ausgeschalteter Korrektur, etwa gleich viel wie 109/210 ohne Schleife.

Auch GSM8K (194) und HumanEval (150) haben sich nicht verändert. Bei LiveCodeBench hatte das Looped-Modell nach 49 Aufgaben 29 gelöst, das normale Modell 27; das liegt innerhalb der Streuung zwischen Läufen. Die Schleife kostet außerdem etwa die Hälfte der Geschwindigkeit, deshalb haben wir sie nicht übernommen.

## Dateien

| Pfad | Inhalt |
|---|---|
| `langfix.bin` | die Korrektur im Basalt-Format, Version 2 (30 Sprachen und das Gate, 30 MB), konvertiert aus `langfix_v4.pt` |
| `langfix_v3c.bin` | die vorige Datei, Version 1 (24 Sprachen, ohne Gate, 24 MB), konvertiert aus `langfix_v3c.pt` |
| `langfix.patch` | die Änderung an Basalt v0.7.0: 7 Dateien, etwa 340 Zeilen |
| `tools/convert_langfix.py` | konvertiert eine `langfix_*.pt` in die `langfix.bin`, die Basalt liest (Format im Kommentar am Dateianfang) |
| `tools/test_langfix.cu`, `tools/check_langfix.py` | elementweise Prüfung des Kernels gegen die Referenzformel |
| `results/leak210_basalt_base.json`, `results/leak210_basalt_fix.json` | alle 210 Antworten der veröffentlichten Läufe, Korrektur aus und an (v3c) |
| `results/v4/` | Läufe vom 2026-12-07: `leak210_basalt_*` (v4, v3c-Neulauf), `accent_basalt_*` (Ungarisch und die neuen Sprachen, aus und v4), `speed_basalt_*` |
