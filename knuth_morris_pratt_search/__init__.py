"""Навчальна реалізація та візуалізація алгоритму Кнута-Морріса-Пратта (KMP).

Пакет розділено на модулі:

* :mod:`knuth_morris_pratt_search.core` — самі алгоритми (``compute_lps``,
  ``kmp_search``, ``kmp_search_all``, інструментовані ``*_steps``), лічильники
  порівнянь (зокрема наївного методу — для контрасту) та утиліти;
* :mod:`knuth_morris_pratt_search.visualization` — функції малювання таблиці
  ``lps``, кроків побудови, вирівнювання «текст ↔ шаблон», стрибків за ``lps``,
  монотонності ``i`` та графіка складності (потребують ``matplotlib``);
* :mod:`knuth_morris_pratt_search.walkthrough` — покрокові панелі «код ↔ дані»
  окремо для ``compute_lps`` і для ``kmp_search`` (потребує ``matplotlib``);
* :mod:`knuth_morris_pratt_search.animation` — збірка анімацій GIF (Pillow) +
  MP4 (ffmpeg).

``core`` та ``i18n`` не тягнуть ``matplotlib``, тож ``import
knuth_morris_pratt_search`` лишається легким; модулі малювання імпортують явно
(``from knuth_morris_pratt_search.visualization import …``).

Приклад::

    from knuth_morris_pratt_search import compute_lps, kmp_search

    print(compute_lps("ABAB"))                 # [0, 0, 1, 2]
    print(compute_lps("AABAA"))                # [0, 1, 0, 1, 2]
    print(kmp_search("ABABDABACDABABCABAB", "ABABCABAB"))  # 10
"""

from .core import (
    Event,
    compute_lps,
    compute_lps_steps,
    count_kmp_comparisons,
    count_lps_comparisons,
    count_naive_comparisons,
    count_search_comparisons,
    kmp_read_positions,
    kmp_search,
    kmp_search_all,
    kmp_search_steps,
    naive_read_positions,
)
from .i18n import get_lang, set_lang, t

__all__ = [
    "compute_lps",
    "kmp_search",
    "kmp_search_all",
    "compute_lps_steps",
    "kmp_search_steps",
    "count_lps_comparisons",
    "count_search_comparisons",
    "count_kmp_comparisons",
    "count_naive_comparisons",
    "kmp_read_positions",
    "naive_read_positions",
    "Event",
    # двомовні підписи (uk/en) — без важких залежностей, тож безпечно тут
    "t",
    "set_lang",
    "get_lang",
]

# Єдине джерело правди для версії пакета: pyproject.toml читає його звідси через
# [tool.setuptools.dynamic] version = { attr = "knuth_morris_pratt_search.__version__" }.
__version__ = "1.0.0"
