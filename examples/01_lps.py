"""Приклад 1 — ПРЕФІКСНА ФУНКЦІЯ (таблиця ``lps``), фаза передобробки.

Головний новий герой розбору, якого не було в наївному методі. Будуємо таблицю
``lps`` **покроково** для шаблонів із конспекту:

* ``"ABAB"`` → ``[0, 0, 1, 2]``;
* ``"AABAA"`` → ``[0, 1, 0, 1, 2]`` — showcase кроку **відкоту** ``length = lps[length-1]``.

Друкує таблиці ``lps`` у форматі конспекту (Індекс / Символ / lps) та повне
покрокове трасування побудови — саме воно дослівно наведене в README. Зберігає
сигнатурні таблиці й кадри побудови в ``docs/images/``. Наприкінці звіряє
:func:`compute_lps` з **незалежною** брутфорс-перевіркою «префікс = суфікс».

Запуск:  ``python examples/01_lps.py``      (українською → docs/images/)
         ``python examples/01_lps.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import LPS_AABAA, LPS_AAAAB, LPS_ABAB, LPS_ABABCABAB, LPS_CASES

import matplotlib.pyplot as plt  # noqa: E402

from knuth_morris_pratt_search.core import compute_lps, compute_lps_steps  # noqa: E402
from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_lps_build_step,
    draw_lps_table,
    lps_trace_rows,
    print_lps_table,
)

# Шаблони, для яких зберігаємо сигнатурні таблиці.
_TABLE_CASES = [LPS_ABAB, LPS_AABAA, LPS_ABABCABAB, LPS_AAAAB]
# Шаблон, який розкладаємо покроково (кадрами) — showcase відкоту.
_SHOWCASE = LPS_AABAA


def _brute_lps(pattern: str):
    """Незалежна (O(m³)) перевірка: для кожного префікса — найбільший власний
    префікс, що є суфіксом. Еталон істини для звірки з :func:`compute_lps`."""
    m = len(pattern)
    lps = [0] * m
    for i in range(m):
        sub = pattern[:i + 1]
        for length in range(i, 0, -1):       # власний: length < i+1
            if sub[:length] == sub[len(sub) - length:]:
                lps[i] = length
                break
    return lps


def print_lps_block(case) -> None:
    """Друкує таблицю lps у форматі конспекту (саме це — у README)."""
    print(t("Шаблон «{p}»: lps = {lps}").format(p=case.pattern, lps=case.expected))
    print_lps_table(case.pattern)
    print()


def print_build_trace(pattern: str) -> None:
    """Друкує покрокове трасування побудови lps (саме воно — у README)."""
    print(t("Покрокова побудова таблиці lps для «{p}»").format(p=pattern))
    _, events = compute_lps_steps(pattern)
    for i, length, ci, cl, verdict in lps_trace_rows(events):
        print(f"  i={i}: {verdict}")
    print()


def main() -> None:
    configure_style()
    print(t("Префіксна функція (таблиця lps)"))
    print()

    # 1) таблиці lps у форматі конспекту (ABAB та AABAA — дослівно в README)
    print_lps_block(LPS_ABAB)
    print_lps_block(LPS_AABAA)

    # 2) покрокове трасування побудови AABAA (showcase кроку відкоту)
    print_build_trace(_SHOWCASE.pattern)

    # 3) сигнатурні таблиці lps для основних шаблонів
    for case in _TABLE_CASES:
        save_figure(draw_lps_table(case.pattern), f"lps_table_{case.name}.png")

    # 4) кадри покрокової побудови AABAA (init + кожна гілка + final)
    _, events = compute_lps_steps(_SHOWCASE.pattern)
    frames = [e for e in events if e["kind"] != "compare" and e["kind"] != "advance"]
    for nn, e in enumerate(frames):
        save_figure(draw_lps_build_step(e), f"lps_build_{_SHOWCASE.name}_{nn:02d}.png")
        plt.close("all")

    # 5) звірка з незалежною брутфорс-перевіркою префікс=суфікс
    for case in LPS_CASES:
        got = compute_lps(case.pattern)
        assert got == case.expected, (case.pattern, got, case.expected)
        assert got == _brute_lps(case.pattern), (case.pattern, got)
    print(t("Звірка: compute_lps збігається з незалежною брутфорс-перевіркою префікс=суфікс ✓"))

    print_saved_location()


if __name__ == "__main__":
    main()
