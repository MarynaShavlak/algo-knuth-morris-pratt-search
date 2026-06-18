"""Приклад 4 — GIF/MP4-анімації для README.

Показує АЛГОРИТМ У РУСІ там, де статичний кадр поступається. Статичні рисунки
(``.png``) генерують приклади 00–03; тут — лише анімації (по одному кадру на
кожну подію журналу):

1. ``lps_build`` — **передобробка**: будуємо таблицю ``lps`` для ``"AABAAAB"``
   (видно, як ``length`` рухається, на розбіжності **відстрибує** ``lps[length-1]``,
   а таблиця заповнюється);
2. ``search_konspekt`` — **пошук** конспект-прикладу (вікнований): шаблон стрибає
   за ``lps``, індекс тексту ``i`` монотонний;
3. ``search_worst`` — найгірший для наївного ``"AAAA…"`` / ``"AAAAB"``: KMP
   лишається лінійним;
4. ``search_not_found`` — шаблон відсутній → ``-1``.

Запуск:  ``python examples/04_animations.py``      (uk → docs/images/)
         ``python examples/04_animations.py en``   (en → docs/images/en/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import print_saved_location, save_anim
from _searches import (
    LPS_AABAAAB,
    SEARCH_KONSPECT,
    SEARCH_NOT_FOUND,
    SEARCH_WORST,
)

from knuth_morris_pratt_search.core import compute_lps_steps, kmp_search_steps  # noqa: E402
from knuth_morris_pratt_search.i18n import t  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_lps_build_step,
    draw_text_pattern,
)

# Тривалість кадру за типом події (мс): відкоти/стрибки/збіги тримаємо довше.
_DUR_LPS = {"init": 1200, "compare": 800, "set": 1100, "fallback": 1500,
            "zero": 1100, "final": 2400}
_DUR_SEARCH = {"init": 1200, "compare": 800, "advance_both": 900, "shift": 1500,
               "advance_i": 700, "match_found": 2600, "not_found": 2600, "final": 1600}


def animate_lps(pattern: str, name: str) -> None:
    """GIF/MP4 побудови таблиці lps (кадр на кожну подію, окрім просування i)."""
    _, events = compute_lps_steps(pattern)
    frames_ev = [e for e in events if e["kind"] != "advance"]
    figures = [draw_lps_build_step(e) for e in frames_ev]
    durations = [_DUR_LPS.get(e["kind"], 800) for e in frames_ev]
    save_anim(figures, name, durations)
    print(t("  {name}: {n} кадрів").format(name=name, n=len(figures)))


def animate_search(text: str, pattern: str, name: str, *, col_window=None) -> None:
    """GIF/MP4 пошуку (кадр на кожну подію, окрім фінального дубля)."""
    _, events = kmp_search_steps(text, pattern)
    frames_ev = [e for e in events if e["kind"] != "final"]
    figures = [draw_text_pattern(e, col_window=col_window) for e in frames_ev]
    durations = [_DUR_SEARCH.get(e["kind"], 800) for e in frames_ev]
    save_anim(figures, name, durations)
    print(t("  {name}: {n} кадрів").format(name=name, n=len(figures)))


def main() -> None:
    configure_style()
    print(t("Генерую GIF/MP4-анімації…"))

    # імена — БЕЗ розширення: save_anim сам додасть .gif (+ .mp4 за наявності ffmpeg)
    animate_lps(LPS_AABAAAB.pattern, "lps_build")                 # передобробка з відкотом
    animate_search(SEARCH_KONSPECT.text, SEARCH_KONSPECT.pattern,
                   "search_konspekt", col_window=(0, 10))          # конспект (вікнований)
    animate_search(SEARCH_WORST.text, SEARCH_WORST.pattern, "search_worst")
    animate_search(SEARCH_NOT_FOUND.text, SEARCH_NOT_FOUND.pattern, "search_not_found")

    print_saved_location()


if __name__ == "__main__":
    main()
