"""Приклад 2 — КОНСПЕКТ-приклад пошуку: ``(raw, "алг")`` → ``4``.

Відтворює головний приклад конспекту: шукаємо шаблон ``"алг"`` у тексті
``"Цей алгоритм …"``. Драйвер ``print(kmp_search(raw, pattern))`` виводить рівно
**4** (символи з позиції 4 — ``а``, ``л``, ``г`` — починають шаблон). Друкує
таблицю ``lps`` шаблону, повне трасування пошуку (одне порівняння на рядок;
видно, що індекс тексту ``i`` лише зростає) та результат; усе це дослівно
наведене в README. Зберігає **вікновані** кадри (текст конспекту довгий — пошук
читає лише його початок).

Запуск:  ``python examples/02_search.py``      (українською → docs/images/)
         ``python examples/02_search.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import SEARCH_KONSPECT, RAW, KONSPECT_PATTERN

from knuth_morris_pratt_search.core import compute_lps, kmp_search, kmp_search_steps  # noqa: E402
from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_text_pattern,
    print_lps_table,
    print_result,
    print_search_trace,
)

EXAMPLE = SEARCH_KONSPECT
# Текст конспекту довгий, але пошук читає лише його початок — показуємо вікно.
_WINDOW = (0, 10)


def main() -> None:
    configure_style()
    print(t("Приклад із конспекту: пошук «{p}»").format(p=EXAMPLE.pattern))
    print()

    # 1) таблиця lps шаблону (для «алг» — тривіальна: [0, 0, 0])
    print(t("Таблиця lps шаблону «{p}»: {lps}").format(
        p=EXAMPLE.pattern, lps=compute_lps(EXAMPLE.pattern)))
    print_lps_table(EXAMPLE.pattern)
    print()

    # 2) драйвер конспекту дослівно — друкує РІВНО 4
    print(t("print(kmp_search(raw, pattern)) виводить: {r}").format(
        r=kmp_search(RAW, KONSPECT_PATTERN)))
    print()

    # 3) повне трасування пошуку (i монотонний; для README — text-блок)
    res, events = kmp_search_steps(EXAMPLE.text, EXAMPLE.pattern)
    print(t("Трасування пошуку (одне порівняння на рядок):"))
    print_search_trace(events)
    print()

    # 4) підсумок + пояснення позиції
    print_result(events)
    print(t("Збіг на позиції {r}: символи з {r} починають «{p}».").format(
        r=res, p=EXAMPLE.pattern))

    # 5) вікновані кадри: перша розбіжність на старті та повний збіг
    first_cmp = next(e for e in events if e["kind"] == "compare")
    save_figure(draw_text_pattern(first_cmp, col_window=_WINDOW),
                "search_konspekt_start.png")
    match = next(e for e in events if e["kind"] == "match_found")
    save_figure(draw_text_pattern(match, col_window=_WINDOW),
                "search_konspekt_match.png")

    # 6) звірка з еталоном істини str.find()
    assert res == EXAMPLE.expected == EXAMPLE.text.find(EXAMPLE.pattern)
    print(t("Звірка: kmp_search == str.find() == {r} ✓").format(r=res))

    print_saved_location()


if __name__ == "__main__":
    main()
