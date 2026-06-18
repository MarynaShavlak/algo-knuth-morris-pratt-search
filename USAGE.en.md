# Quick start

[🇺🇦 Українська](USAGE.md)  ·  **🇬🇧 English**

> Part of the documentation for [“The Knuth–Morris–Pratt (KMP) algorithm: a step-by-step walkthrough”](README.en.md). This page covers installation and running the examples and tests. For the repository structure see [PROJECT_STRUCTURE.en.md](PROJECT_STRUCTURE.en.md).

> **Requires Python ≥ 3.8.** The code uses `from __future__ import annotations`, so it works on 3.8+ (developed and tested on 3.12).

```bash
# 1. Dependencies
pip install -r requirements.txt
# or install the package in development mode:
pip install -e .
# (optional) MP4 video for the animations without root — adds ffmpeg from imageio-ffmpeg:
pip install -e ".[video]"

# 2. Reproduce all figures and console output (English → docs/images/en/)
python examples/00_intuition.py en          # intuition: the lps idea + one search jump
python examples/01_lps.py en                # PHASE 1: the prefix function (lps tables, fall-back step)
python examples/02_search.py en             # PHASE 2: the notes example, searching for «алг» → 4
python examples/03_vs_naive.py en           # KMP vs naive: counters, i monotonicity, chart
python examples/04_animations.py en         # GIF+MP4 animations: building lps + search in motion
python examples/05_code_walkthrough.py en   # code ↔ data panels for both phases separately
python examples/06_full_walkthrough.py en   # full notes trace (13 frames) + auto block in README

# 3. Ukrainian (the default → docs/images/) — drop the `en` argument:
python examples/01_lps.py
python examples/04_animations.py
```

The seven scripts together generate **34 static figures** (`.png`, including the 13 full-trace frames in `docs/images/walkthrough/`), **6 GIF animations** (`.gif`) and **6 MP4 videos** (`.mp4`) in [`docs/images/`](docs/images) and print console output; with the `en` argument the same media in English go to [`docs/images/en/`](docs/images/en). The `06_full_walkthrough.py` example additionally updates the full-trace block in the README between the `<!-- WALKTHROUGH:START/END -->` markers (idempotently). They run in a few seconds (animations up to about half a minute). **MP4** is encoded only if `ffmpeg` is available (system-wide or from `imageio-ffmpeg`); without it only GIFs are built — the build never fails.

Verify the algorithm's correctness (results are cross-checked against the built-in `str.find()`):

```bash
python tests/test_core.py     # core correctness (no external dependencies)
python tests/test_smoke.py    # smoke: rendering, GIF and i18n do not fail (matplotlib, pillow)
# or both via pytest (pip install -e ".[dev]"):
pytest
```

`test_core.py` covers the `lps` table matching the notes reference values and an **independent** brute-force prefix=suffix check; `kmp_search` matching the built-in `str.find()` (all cases + a series of random inputs); the notes reproduction (`kmp_search(raw, "алг") == 4`); `kmp_search_all` (all occurrences, including overlapping); the **monotonicity of `i`** (the journal never decreases the text index); **linearity** (`≤ 2·(n+m)` comparisons, while on the pathological input KMP substantially beats naive); and edge cases (empty pattern → `IndexError`/safe handling, pattern longer than text → `-1`, pattern == text → `0`, single character). The smoke tests in `test_smoke.py` check that every drawing function of both phases and the GIF assembly run without errors, the full-trace invariant, and that **all Cyrillic labels have an English translation** (the `missing_translations` audit).

Minimal library usage:

```python
from knuth_morris_pratt_search import compute_lps, kmp_search, kmp_search_all

print(compute_lps("ABAB"))                             # [0, 0, 1, 2]
print(compute_lps("AABAA"))                            # [0, 1, 0, 1, 2]
print(kmp_search("ABABDABACDABABCABAB", "ABABCABAB"))  # 10
print(kmp_search_all("ABABAB", "AB"))                  # [0, 2, 4]
```
