"""Приклад 5 — покрокова візуалізація «код ↔ дані» ОКРЕМО для двох фаз KMP.

Кожен крок = рядок із двох панелей: ліворуч код алгоритму з **підсвіченими
активними рядками** (колір показує гілку, що спрацювала), праворуч — **дані** саме
на цьому кроці. Логіку див. у ``knuth_morris_pratt_search/walkthrough.py``.

Дві фази — дві панелі:

* **передобробка** ``compute_lps`` для ``"ABABCABAB"`` (праворуч — таблиця ``lps``,
  що будується; цей шаблон демонструє крок **відкоту** ``length = lps[length-1]``);
* **пошук** ``kmp_search`` для канонічного ``"ABABDABACDABABCABAB"`` /
  ``"ABABCABAB"`` (праворуч — вирівнювання «текст ↔ шаблон» зі **стрибками** за
  ``lps`` і зеленим бордюром).

Текст конспекту (``"Цей алгоритм …"``) для сітки «код ↔ вирівнювання» задовгий
(>100 символів), тож тут беремо коротший канонічний приклад наївного — він
вправляє і відкіт ``lps``, і стрибки пошуку (сам конспект-пошук розібрано в
прикладах 02 і 06). Кожна фаза дає **статичну сітку** (лише розв'язки) і **повну
анімацію** (з проміжними кадрами-порівняннями).

Запуск:  ``python examples/05_code_walkthrough.py``      (uk → docs/images/)
         ``python examples/05_code_walkthrough.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim, save_figure
from _searches import LPS_ABABCABAB, SEARCH_CANONICAL

import matplotlib.pyplot as plt  # noqa: E402

from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import configure_style  # noqa: E402
from knuth_morris_pratt_search.walkthrough import (  # noqa: E402
    build_lps_steps,
    build_search_steps,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

# Тривалість кадру анімації за типом кроку (мс).
_DUR = {"init": 1500, "compare": 800, "set": 1200, "fallback": 1500, "zero": 1100,
        "advance_both": 1000, "shift": 1600, "advance_i": 800, "match_found": 2600,
        "not_found": 2600, "final": 2400}


def _walkthrough(steps, grid_name: str, anim_name: str, grid_title: str) -> None:
    """Зберігає статичну сітку (розв'язки) і повну анімацію для одного журналу."""
    shown = pick_illustrative(steps)
    grid = draw_code_walkthrough_grid(shown, grid_title)
    save_figure(grid, grid_name + ".png")
    plt.close(grid)
    print(t("  {name}: сітка, {n} рядків").format(name=grid_name, n=len(shown)))

    figures = [render_code_step(s) for s in steps]
    durations = [_DUR.get(s["kind"], 800) for s in steps]
    save_anim(figures, anim_name, durations)
    print(t("  {name}: анімація, {n} кадрів").format(name=anim_name, n=len(figures)))


def main() -> None:
    configure_style()
    print(t("Генерую покрокові панелі «код ↔ дані»…"))

    # 1) передобробка: compute_lps для ABABCABAB (із кроком відкоту)
    _walkthrough(
        build_lps_steps(LPS_ABABCABAB.pattern),
        "code_lps_grid", "code_lps_walk",
        t("Побудова lps «{p}»: код ↔ таблиця").format(p=LPS_ABABCABAB.pattern))

    # 2) пошук: kmp_search для канонічного прикладу (зі стрибками за lps)
    _walkthrough(
        build_search_steps(SEARCH_CANONICAL.text, SEARCH_CANONICAL.pattern),
        "code_search_grid", "code_search_walk",
        t("Пошук «{p}»: код ↔ вирівнювання").format(p=SEARCH_CANONICAL.pattern))

    print_saved_location()


if __name__ == "__main__":
    main()
