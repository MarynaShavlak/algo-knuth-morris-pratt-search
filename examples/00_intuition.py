"""Приклад 0 — інтуїція алгоритму Кнута-Морріса-Пратта.

Ілюстрації для розділу «Інтуїція» README: чому повторно порівнювати вже звірені
символи марно (відсилання до наївного методу) та головна ідея KMP — **пам'ятати
вже зіставлений префікс** і стрибати за таблицею ``lps``, замість починати з нуля.
Один маленький приклад ``lps`` + один крок пошуку зі стрибком. Усі рисунки
зберігаються в ``docs/images/``.

Запуск:  ``python examples/00_intuition.py``      (українською → docs/images/)
         ``python examples/00_intuition.py en``   (англійською → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_figure
from _searches import LPS_ABAB, SEARCH_CANONICAL

from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_intuition,
    draw_lps_table,
)


def main() -> None:
    configure_style()

    # 1) проста таблиця lps — головний новий герой розбору
    save_figure(draw_lps_table(LPS_ABAB.pattern), "intro_lps_table.png")

    # 2) ідея KMP: не перечитувати вже звірений префікс (таблиця lps + один стрибок)
    save_figure(
        draw_intuition(pattern=LPS_ABAB.pattern, text=SEARCH_CANONICAL.text,
                       search_pattern=SEARCH_CANONICAL.pattern),
        "intuition.png")

    print(t("Збережено рисунки інтуїції: ідея lps та один стрибок пошуку."))
    print_saved_location()


if __name__ == "__main__":
    main()
