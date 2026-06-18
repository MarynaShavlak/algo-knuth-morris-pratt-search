"""Дані прикладів — єдине джерело правди для всіх навчальних інстансів KMP.

Два типи інстансів:

* :class:`LpsCase` — для **фази передобробки**: лише шаблон + очікувана таблиця
  ``lps`` + підпис. На них будують таблиці ``lps`` (фаза 1).
* :class:`SearchCase` — для **фази пошуку**: текст + шаблон + підпис + очікувана
  позиція першого входження. На них трасують пошук (фаза 2).

Самі рядки-**дані** (шаблони ``"ABAB"``, ``"AABAA"`` тощо; головний рядок
конспекту :data:`RAW` і шаблон :data:`KONSPECT_PATTERN`) мовно нейтральні й
лишаються кирилицею/латиницею в **обох** мовах — перекладаються лише підписи
(``caption``). Приклади імпортують потрібний інстанс звідси, тож дані визначені
рівно один раз.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class LpsCase:
    """Інстанс фази передобробки: шаблон + очікувана таблиця ``lps`` + підпис."""

    pattern: str
    expected: List[int]
    caption: str
    name: str = ""

    @property
    def m(self) -> int:
        return len(self.pattern)


@dataclass(frozen=True)
class SearchCase:
    """Інстанс фази пошуку: текст + шаблон + підпис + очікувана позиція."""

    text: str
    pattern: str
    caption: str
    expected: int          # позиція першого входження (як str.find), або -1
    name: str = ""


# ---------------------------------------------------------------------------
# Рядок-дані з конспекту (НЕ перекладається): головний приклад пошуку.
# print(kmp_search(RAW, KONSPECT_PATTERN)) виводить рівно 4.
# ---------------------------------------------------------------------------
RAW = ("Цей алгоритм часто використовується в текстових редакторах та системах "
       "пошуку для ефективного знаходження підрядка в тексті.")
KONSPECT_PATTERN = "алг"


# ---------------------------------------------------------------------------
# LPS-кейси (тільки шаблон)
# ---------------------------------------------------------------------------
#: Конспект: «ABAB» → [0, 0, 1, 2].
LPS_ABAB = LpsCase("ABAB", [0, 0, 1, 2], caption="приклад із конспекту", name="ABAB")

#: Конспект: «AABAA» → [0, 1, 0, 1, 2] — showcase кроку відкоту length = lps[length-1].
LPS_AABAA = LpsCase("AABAA", [0, 1, 0, 1, 2],
                    caption="конспект: showcase кроку відкоту", name="AABAA")

#: Шаблон наївного прикладу — для прямого контрасту.
LPS_ABABCABAB = LpsCase("ABABCABAB", [0, 0, 1, 2, 0, 1, 2, 3, 4],
                        caption="шаблон наївного прикладу", name="ABABCABAB")

#: Патологічний шаблон.
LPS_AAAAB = LpsCase("AAAAB", [0, 1, 2, 3, 0], caption="патологічний шаблон", name="AAAAB")

#: Багатий відкіт.
LPS_AABAAAB = LpsCase("AABAAAB", [0, 1, 0, 1, 2, 2, 3],
                      caption="багатий відкіт", name="AABAAAB")

#: Усі LPS-кейси (для тестів і прикладу 01).
LPS_CASES: List[LpsCase] = [LPS_ABAB, LPS_AABAA, LPS_ABABCABAB, LPS_AAAAB, LPS_AABAAAB]


# ---------------------------------------------------------------------------
# ПОШУК-кейси (текст, шаблон)
# ---------------------------------------------------------------------------
#: Головний приклад конспекту: позиція 4 (Ц,е,й,␣,а,л,г → «алг» з індексу 4).
SEARCH_KONSPECT = SearchCase(RAW, KONSPECT_PATTERN,
                             caption="головний приклад конспекту", expected=4,
                             name="konspect")

#: Канонічний приклад наївного — для прямого порівняння кількості порівнянь.
SEARCH_CANONICAL = SearchCase("ABABDABACDABABCABAB", "ABABCABAB",
                              caption="канонічний приклад (контраст із наївним)",
                              expected=10, name="canonical")

#: Найгірший для наївного: KMP лінійний, наївний O(n·m).
SEARCH_WORST = SearchCase("AAAAAAAAAA", "AAAAB",
                          caption="найгірший для наївного", expected=-1, name="worst")

#: Шаблон відсутній → -1.
SEARCH_NOT_FOUND = SearchCase("ABCABDABABABD", "ABABABC",
                              caption="шаблон відсутній", expected=-1, name="not_found")

#: Множинні (перекривні) входження: kmp_search → перше (0), kmp_search_all → усі.
SEARCH_MULTI = SearchCase("ABABAB", "AB", caption="множинні входження",
                          expected=0, name="multi")

#: Усі ПОШУК-кейси (для тестів і прикладу 03).
SEARCH_CASES: List[SearchCase] = [
    SEARCH_KONSPECT, SEARCH_CANONICAL, SEARCH_WORST, SEARCH_NOT_FOUND, SEARCH_MULTI,
]

# ---------------------------------------------------------------------------
# Крайові випадки (для тестів)
# ---------------------------------------------------------------------------
#: (текст, шаблон, очікувана позиція) — порожній/довший/рівний/один символ.
EDGE_CASES = [
    ("abcabc", "", 0),         # порожній шаблон (str.find("abcabc","") == 0)
    ("ab", "abc", -1),         # шаблон довший за текст
    ("abc", "abc", 0),         # шаблон == текст
    ("abcabc", "c", 2),        # шаблон з одного символу
]
