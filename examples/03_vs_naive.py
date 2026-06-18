"""Приклад 3 — KMP проти наївного методу (головний пейофф).

На тих самих входах звіряємо **кількість посимвольних порівнянь** наївного методу
та KMP (передобробка ``lps`` + пошук):

* **канонічний** ``"ABABDABACDABABCABAB"`` / ``"ABABCABAB"`` — той самий приклад,
  що в розборі наївного. Чесно: на такому **короткому** вході наївний робить
  29 порівнянь, а KMP — 32 (передобробка 9 + пошук 23). Тобто разом KMP тут НЕ
  виграє: префіксна функція — це **одноразова** ціна. Але сам **пошук** KMP читає
  менше символів тексту (23 < 29) і, головне, **жодного не перечитує**.
* **патологічний** ``"AAAA…"`` / ``"AAA…B"`` — отут видно різницю асимптотик:
  наївний росте як :math:`O(n\\cdot m)` (до :math:`O(n^2)` при ``m ≈ n``), а KMP
  лишається лінійним :math:`O(n+m)`. Зі зростанням ``n`` наївний випереджає KMP у
  рази й десятки разів.

Малює драбинки «наївний проти KMP», діаграму монотонності ``i`` (KMP не
відкочується, наївний — «пилка») та графік складності. Усі рисунки — у
``docs/images/``.

Запуск:  ``python examples/03_vs_naive.py``      (українською → docs/images/)
         ``python examples/03_vs_naive.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import SEARCH_CANONICAL, SEARCH_WORST

from knuth_morris_pratt_search.core import (  # noqa: E402
    count_kmp_comparisons,
    count_naive_comparisons,
    kmp_search_steps,
)
from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_complexity,
    draw_i_monotonic,
    draw_vs_naive,
)

# Розміри тексту для таблиці масштабування патологічного випадку (m ≈ n/2).
_SCALE_NS = [16, 32, 64, 128, 256]


def report(case) -> None:
    """Друкує лічильники наївного методу та KMP на одному вході (чесно)."""
    naive_c = count_naive_comparisons(case.text, case.pattern)
    kmp = count_kmp_comparisons(case.text, case.pattern)
    print(t("Вхід: текст «{t}», шаблон «{p}»").format(t=case.text, p=case.pattern))
    print(t("  наївний: {c} порівнянь").format(c=naive_c))
    print(t("  KMP: {c} порівнянь (lps {l} + пошук {s})").format(
        c=kmp["total"], l=kmp["lps"], s=kmp["search"]))
    print(t("  пошук KMP читає менше символів тексту: {s} проти {n} (а перечитувань — 0)").format(
        s=kmp["search"], n=naive_c))
    print()


def print_scaling() -> None:
    """Таблиця масштабування: наївний O(n·m)/O(n²) проти KMP O(n+m)."""
    print(t("Масштабування патологічного випадку (текст «AAAA…», шаблон «AAA…B», m ≈ n/2):"))
    for n in _SCALE_NS:
        text, pattern = "A" * n, "A" * (n // 2 - 1) + "B"
        nv = count_naive_comparisons(text, pattern)
        k = count_kmp_comparisons(text, pattern)["total"]
        print(t("  n={n}: наївний {nv} порівнянь, KMP {k} — наївний у {x} раза(ів) більше").format(
            n=n, nv=nv, k=k, x=round(nv / k, 1)))
    print()


def main() -> None:
    configure_style()
    print(t("KMP проти наївного методу"))
    print()

    # 1) канонічний приклад наївного — чесне порівняння на короткому вході
    report(SEARCH_CANONICAL)
    save_figure(draw_vs_naive(SEARCH_CANONICAL.text, SEARCH_CANONICAL.pattern),
                "vs_naive_canonical.png")
    save_figure(draw_i_monotonic(SEARCH_CANONICAL.text, SEARCH_CANONICAL.pattern),
                "i_monotonic.png")

    # 2) найгірший для наївного (фіксований приклад конспекту)
    report(SEARCH_WORST)
    save_figure(draw_vs_naive(SEARCH_WORST.text, SEARCH_WORST.pattern),
                "vs_naive_worst.png")

    # 3) масштабування: тут наївний вибухає, а KMP лишається лінійним
    print_scaling()

    # 4) графік складності: O(n+m) проти O(n·m)/O(n²)
    save_figure(draw_complexity(n_max=60), "complexity.png")

    # 5) перевірка монотонності i у KMP (журнал ніколи не зменшує i)
    _, events = kmp_search_steps(SEARCH_CANONICAL.text, SEARCH_CANONICAL.pattern)
    i_values = [int(e["i"]) for e in events if e["i"] is not None]
    assert all(b >= a for a, b in zip(i_values, i_values[1:])), "i відкотився!"
    print(t("i у KMP жодного разу не відкотився ✓ (на відміну від наївного)"))

    print_saved_location()


if __name__ == "__main__":
    main()
