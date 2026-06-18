"""Тести коректності алгоритму Кнута-Морріса-Пратта.

Покривають те, про що йдеться в README:

* **таблиця ``lps``** збігається з очікуваними еталонами конспекту
  (``ABAB → [0,0,1,2]``, ``AABAA → [0,1,0,1,2]``, ``ABABCABAB`` тощо) **і** з
  **незалежною** брутфорс-перевіркою «префікс = суфікс» на серії шаблонів;
* **``kmp_search``** повертає той самий індекс, що вбудований ``str.find()`` —
  на всіх навчальних кейсах, крайових випадках і серії **випадкових** входів
  (``str.find()`` — еталон істини);
* **відтворення конспекту**: ``kmp_search(raw, "алг") == 4``;
* **``kmp_search_all``** повертає всі стартові позиції (звірка з ручним
  find-циклом, зокрема перекривні входження);
* **монотонність ``i``**: журнал пошуку ніколи не зменшує ``i``;
* **лінійність**: сумарна кількість порівнянь ``≤ 2·(n+m)``, а на найгіршому для
  наївного вході KMP робить ІСТОТНО менше порівнянь;
* **крайові випадки**: порожній шаблон (дослівний ``kmp_search`` дає
  ``IndexError``, а ``kmp_search_all``/``kmp_search_steps`` — безпечні), шаблон
  довший за текст → ``-1``, шаблон == текст → ``0``, один символ;
* **узгодженість обох журналів подій** (на них стоять усі візуалізації).

Запуск::

    pytest                       # якщо встановлено pytest
    python tests/test_core.py    # без pytest (вбудований раннер)
"""

from __future__ import annotations

import os
import random
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "examples")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from knuth_morris_pratt_search.core import (  # noqa: E402
    compute_lps,
    compute_lps_steps,
    count_kmp_comparisons,
    count_naive_comparisons,
    kmp_search,
    kmp_search_all,
    kmp_search_steps,
)
from _searches import (  # noqa: E402
    EDGE_CASES,
    KONSPECT_PATTERN,
    LPS_CASES,
    RAW,
    SEARCH_CASES,
)


# ---------------------------------------------------------------------------
# Незалежні еталони істини (брутфорс)
# ---------------------------------------------------------------------------
def _brute_lps(pattern):
    """O(m³) перевірка: найбільший власний префікс, що є суфіксом, для кожного i."""
    m = len(pattern)
    lps = [0] * m
    for i in range(m):
        sub = pattern[:i + 1]
        for length in range(i, 0, -1):
            if sub[:length] == sub[len(sub) - length:]:
                lps[i] = length
                break
    return lps


def _brute_all(text, pattern):
    """Усі стартові позиції входжень (зокрема перекривні) — ручний find-цикл."""
    m, n = len(pattern), len(text)
    if m == 0:
        return list(range(n + 1))
    return [i for i in range(n - m + 1) if text[i:i + m] == pattern]


# ---------------------------------------------------------------------------
# Фаза 1 — таблиця lps
# ---------------------------------------------------------------------------
def test_lps_matches_konspekt_tables():
    """compute_lps дорівнює очікуваним таблицям конспекту."""
    for case in LPS_CASES:
        assert compute_lps(case.pattern) == case.expected, case.pattern


def test_lps_matches_bruteforce():
    """compute_lps == незалежна брутфорс-перевірка префікс=суфікс (кейси + випадкові)."""
    for case in LPS_CASES:
        assert compute_lps(case.pattern) == _brute_lps(case.pattern), case.pattern
    rng = random.Random(20260618)
    for _ in range(400):
        m = rng.randint(0, 14)
        pat = "".join(rng.choice("AB") for _ in range(m))   # малий алфавіт → багаті префікси
        assert compute_lps(pat) == _brute_lps(pat), pat


def test_lps_steps_result_matches():
    """Інструментована compute_lps_steps дає ту саму таблицю, що compute_lps."""
    for case in LPS_CASES:
        lps, _ = compute_lps_steps(case.pattern)
        assert lps == case.expected == compute_lps(case.pattern), case.pattern


# ---------------------------------------------------------------------------
# Фаза 2 — пошук
# ---------------------------------------------------------------------------
def test_kmp_matches_strfind_on_cases():
    """kmp_search == str.find() на всіх навчальних пошук-кейсах."""
    for case in SEARCH_CASES:
        got = kmp_search(case.text, case.pattern)
        assert got == case.text.find(case.pattern) == case.expected, case.name


def test_konspekt_reproduction():
    """Відтворення конспекту: kmp_search(raw, «алг») == 4."""
    assert kmp_search(RAW, KONSPECT_PATTERN) == 4
    assert RAW.find(KONSPECT_PATTERN) == 4


def test_kmp_search_all_matches_bruteforce():
    """kmp_search_all == ручний find-цикл (зокрема перекривні входження)."""
    cases = [
        ("ABABAB", "AB"),       # [0, 2, 4]
        ("AAAA", "AA"),         # [0, 1, 2] — перекривні
        ("ABABDABACDABABCABAB", "ABABCABAB"),
        ("AAAAAAAAAA", "AAAAB"),  # []
        ("abcabcabc", "abc"),
        (RAW, KONSPECT_PATTERN),
    ]
    for text, pattern in cases:
        assert kmp_search_all(text, pattern) == _brute_all(text, pattern), (text, pattern)
    assert kmp_search_all("ABABAB", "AB") == [0, 2, 4]
    assert kmp_search_all("AAAA", "AA") == [0, 1, 2]


def test_random_fuzz_kmp_equals_strfind():
    """Серія випадкових (текст, шаблон): kmp_search == str.find(), all == ручний цикл."""
    rng = random.Random(424242)
    for _ in range(800):
        text = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 30)))
        pattern = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 6)))
        assert kmp_search(text, pattern) == text.find(pattern), (text, pattern)
        assert kmp_search_all(text, pattern) == _brute_all(text, pattern), (text, pattern)


def test_steps_result_matches_kmp_search():
    """kmp_search_steps повертає той самий результат, що kmp_search (непорожні шаблони)."""
    for case in SEARCH_CASES:
        result, _ = kmp_search_steps(case.text, case.pattern)
        assert result == kmp_search(case.text, case.pattern), case.name


# ---------------------------------------------------------------------------
# Монотонність i та лінійність
# ---------------------------------------------------------------------------
def test_i_never_rolls_back():
    """Журнал пошуку НІКОЛИ не зменшує індекс тексту i (на всіх кейсах + випадкових)."""
    inputs = [(c.text, c.pattern) for c in SEARCH_CASES]
    rng = random.Random(7)
    for _ in range(200):
        text = "".join(rng.choice("AB") for _ in range(rng.randint(0, 25)))
        pattern = "".join(rng.choice("AB") for _ in range(rng.randint(1, 5)))
        inputs.append((text, pattern))
    for text, pattern in inputs:
        _, events = kmp_search_steps(text, pattern)
        i_values = [int(e["i"]) for e in events if e["i"] is not None]
        assert all(b >= a for a, b in zip(i_values, i_values[1:])), (text, pattern)
        assert bool(events[-1]["i_monotonic"]) is True


def test_linear_comparison_bound():
    """Сумарна кількість порівнянь KMP ≤ 2·(n+m) — лінійність."""
    rng = random.Random(99)
    for _ in range(400):
        text = "".join(rng.choice("AB") for _ in range(rng.randint(1, 40)))
        pattern = "".join(rng.choice("AB") for _ in range(rng.randint(1, 8)))
        total = count_kmp_comparisons(text, pattern)["total"]
        n, m = len(text), len(pattern)
        assert total <= 2 * (n + m), (text, pattern, total)


def test_kmp_beats_naive_on_pathological():
    """На найгіршому для наївного вході KMP робить ІСТОТНО менше порівнянь."""
    for n in (32, 64, 128):
        text, pattern = "A" * n, "A" * (n // 2 - 1) + "B"
        naive = count_naive_comparisons(text, pattern)
        kmp = count_kmp_comparisons(text, pattern)["total"]
        assert kmp < naive, (n, kmp, naive)
        assert kmp * 2 < naive, (n, kmp, naive)   # «істотно» менше (понад удвічі)


# ---------------------------------------------------------------------------
# Крайові випадки
# ---------------------------------------------------------------------------
def test_edge_cases_strfind():
    """Крайові випадки (шаблон довший / == текст / один символ) == str.find()."""
    for text, pattern, expected in EDGE_CASES:
        if pattern == "":
            continue   # порожній шаблон обробляємо окремо нижче
        assert kmp_search(text, pattern) == text.find(pattern) == expected, (text, pattern)


def test_empty_pattern():
    """Порожній шаблон: дослівний kmp_search дає IndexError; безпечні версії — 0/усі позиції."""
    # дослівний код конспекту: pattern[0] на порожньому шаблоні → IndexError
    raised = False
    try:
        kmp_search("abc", "")
    except IndexError:
        raised = True
    assert raised, "дослівний kmp_search мав дати IndexError на порожньому шаблоні"
    # безпечна обробка
    result, _ = kmp_search_steps("abc", "")
    assert result == 0 == "abc".find("")
    assert kmp_search_all("abc", "") == [0, 1, 2, 3]
    assert kmp_search_all("", "") == [0]


def test_pattern_equals_text():
    assert kmp_search("abcabc", "abcabc") == 0
    assert kmp_search_all("abc", "abc") == [0]


def test_pattern_longer_than_text():
    assert kmp_search("ab", "abc") == -1
    assert kmp_search_all("ab", "abcde") == []


def test_single_char_pattern():
    assert kmp_search("abcabc", "c") == 2
    assert kmp_search_all("abcabc", "a") == [0, 3]


# ---------------------------------------------------------------------------
# Узгодженість журналів подій
# ---------------------------------------------------------------------------
def test_lps_journal_consistency():
    """Журнал побудови lps узгоджений: лічильник росте, фінал = готова таблиця."""
    lps, events = compute_lps_steps("ABABCABAB")
    assert events[0]["kind"] == "init"
    assert events[-1]["kind"] == "final"
    assert list(events[-1]["lps"]) == lps == compute_lps("ABABCABAB")
    prev = 0
    for e in events:
        assert e["comparisons"] >= prev          # лічильник не спадає
        prev = e["comparisons"]
        assert e["phase"] == "lps"
    # кожне compare має відповідну гілку set/fallback/zero одразу після
    kinds = [e["kind"] for e in events]
    assert kinds.count("compare") == sum(kinds.count(k) for k in ("set", "fallback", "zero"))


def test_search_journal_consistency():
    """Журнал пошуку узгоджений: лічильник росте, фінал = правильний результат."""
    result, events = kmp_search_steps("ABABDABACDABABCABAB", "ABABCABAB")
    assert events[0]["kind"] == "init"
    assert events[-1]["kind"] == "final"
    assert int(events[-1]["result"]) == result == 10
    prev = 0
    for e in events:
        assert e["comparisons"] >= prev
        prev = e["comparisons"]
        assert e["phase"] == "search"
        # offset = i - j завжди
        if e["i"] is not None and e["j"] is not None:
            assert int(e["offset"]) == int(e["i"]) - int(e["j"])
    # кожна подія shift несе величину стрибка jump >= 1
    for e in events:
        if e["kind"] == "shift":
            assert int(e["jump"]) >= 1


# ---------------------------------------------------------------------------
# Мінімальний раннер на випадок, якщо pytest не встановлено
# ---------------------------------------------------------------------------
def _run_without_pytest():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except AssertionError as exc:
            failures += 1
            print(f"FAIL  {test.__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
