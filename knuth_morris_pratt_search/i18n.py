# -*- coding: utf-8 -*-
"""Двомовні підписи для візуалізацій (uk за замовчуванням / en).

Замість важкої інфраструктури ``gettext``/``.po`` тут застосовано прийом
**«вихідний рядок — це і є ключ»**: ключем у словнику перекладів виступає сам
український рядок. Наслідки:

* **Мова за замовчуванням лишається байт-у-байт незмінною.** Коли ``LANG == "uk"``,
  :func:`t` повертає аргумент *без жодного пошуку* — український вивід (і всі
  раніше згенеровані рисунки) ідентичні тим, що були б і без i18n узагалі.
* **Відсутній переклад «деградує» безпечно** до вихідного рядка (``_EN.get(s, s)``):
  забули перекласти — отримаєте український підпис, а не ``KeyError`` чи ``"???"``.
* **Нуль інфраструктури** — один Python-файл, жодних білд-кроків.

Оркестратор (скрипти ``examples/``) перемикає мову через :func:`set_lang`
(``"en"`` із аргументів CLI) і кладе рисунки в ``docs/images/en/``. Той самий код
малювання, той самий білдер — змінюється лише глобальний ``LANG``, і всі виклики
:func:`t` всередині повертають переклад. Жодна функція-фігура не знає про мову.

Самі рядки-**дані** мовно нейтральні й **НЕ перекладаються**: шаблони ``"ABAB"``,
``"AABAA"`` тощо, головний рядок конспекту (``"Цей алгоритм …"``) та шаблон
``"алг"`` лишаються кирилицею в обох мовах — як ``ABAB`` у наївному розборі.
Перекладаємо лише **підписи**.

Правила вживання у коді фігур:

* обгортайте **шаблон**, а не результат: ``t("…{x}…").format(x=v)``, ніколи
  ``t(f"…{v}…")`` — інакше ключ щоразу інакший і переклад не знайдеться;
* ключ у :data:`_EN` має збігатися з рядком у коді **символ-у-символ**, включно з
  пробілами, переносами ``\\n``, тире (``–`` en-dash ≠ ``-`` дефіс), стрілками
  (``→``, ``↔``, ``↘``) та позначками ``✓``/``✗``;
* суто символьні/числові рядки (без жодного українського слова — напр.
  ``"j = lps[j-1]"``) у словник НЕ заносимо: :func:`t` поверне їх незмінними, а
  виглядають вони однаково обома мовами.
"""

from __future__ import annotations

import re
from typing import Dict, Set

#: Мова за замовчуванням (= вихідна мова рядків-ключів у коді).
LANG = "uk"

#: Будь-яка кирилична літера — ознака «це український рядок, а не формула/символи».
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")

#: Аудит повноти перекладу: рядки з кирилицею, які в режимі ``en`` НЕ знайшлися в
#: :data:`_EN` (тобто лишилися б українськими). Наповнюється на льоту в :func:`t`;
#: має бути порожнім після повного прогону ``en`` — це й перевіряють тести/збірка.
missing_translations: Set[str] = set()


def set_lang(lang: str) -> None:
    """Встановити мову підписів: ``"uk"`` (типово) або ``"en"``."""
    global LANG
    assert lang in ("uk", "en"), lang
    LANG = lang


def get_lang() -> str:
    """Повернути поточну мову підписів (``"uk"`` або ``"en"``)."""
    return LANG


def t(s: str) -> str:
    """Повернути підпис мовою :data:`LANG` (ключ — вихідний український рядок).

    Для ``LANG == "uk"`` повертає ``s`` без змін (нульовий ризик регресій); для
    ``"en"`` — переклад із :data:`_EN`, а якщо його немає — безпечно сам ``s``.
    Якщо в режимі ``en`` рядок містить кирилицю, але перекладу немає, він
    запам'ятовується в :data:`missing_translations` (мовчазний аудит — не падаємо,
    лише фіксуємо «забутий» ключ).
    """
    if LANG == "uk":
        return s                # мова за замовчуванням: жодного пошуку, байт-у-байт
    out = _EN.get(s)
    if out is None:
        if _CYRILLIC.search(s):
            missing_translations.add(s)   # забутий/неточний ключ — фіксуємо для аудиту
        return s                # відсутній ключ -> безпечно повертаємо вихідний рядок
    return out


# ---------------------------------------------------------------------------
# Словник перекладів (uk -> en).
#
# Згруповано за місцем появи. Шаблони з {плейсхолдерами} перекладені цілком — у
# коді їх викликають як t(шаблон).format(...). НЕ перейменовуйте плейсхолдери:
# їхні імена мусять збігатися з тими, що у виклику .format().
# ---------------------------------------------------------------------------
_EN: Dict[str, str] = {
    # --- visualization: спільні підписи рядків текст/шаблон --------------------
    "текст": "text",
    "шаблон": "pattern",
    "шукаємо шаблон: «{p}»": "searching for pattern: «{p}»",
    "індекс": "index",

    # --- visualization: таблиця lps (префіксна функція) ------------------------
    "Префіксна функція (таблиця lps) для «{p}»": "Prefix function (lps table) for «{p}»",
    "Символ": "Symbol",
    "Індекс": "Index",
    "префікс = суфікс завдовжки {L}": "prefix = suffix of length {L}",
    "префікс": "prefix",
    "суфікс": "suffix",
    "тут lps[{i}] = {v}: «{s}» — і префікс, і суфікс":
        "here lps[{i}] = {v}: «{s}» is both a prefix and a suffix",
    "власного префікса-суфікса немає → lps[{i}] = 0":
        "no proper prefix-suffix → lps[{i}] = 0",

    # --- visualization: крок побудови lps --------------------------------------
    "Побудова lps для «{p}»": "Building lps for «{p}»",
    "Старт: lps[0] = 0 (один символ не має власного префікса-суфікса)":
        "Start: lps[0] = 0 (a single char has no proper prefix-suffix)",
    "Крок i = {i}, length = {L}": "Step i = {i}, length = {L}",
    "Готово: lps = {lps}": "Done: lps = {lps}",
    "порівнюємо pattern[{i}] = «{ci}» і pattern[{L}] = «{cl}»":
        "compare pattern[{i}] = «{ci}» and pattern[{L}] = «{cl}»",
    "«{ci}» = «{cl}» → збіг: length = {L}, lps[{i}] = {L}":
        "«{ci}» = «{cl}» → match: length = {L}, lps[{i}] = {L}",
    "«{ci}» ≠ «{cl}», length = {L} ≠ 0 → відкочуємо length = lps[{L1}] = {nl} (i не рухається)":
        "«{ci}» ≠ «{cl}», length = {L} ≠ 0 → fall back length = lps[{L1}] = {nl} (i stays)",
    "«{ci}» ≠ «{cl}», length = 0 → lps[{i}] = 0": "«{ci}» ≠ «{cl}», length = 0 → lps[{i}] = 0",
    "length": "length",

    # --- visualization: крок пошуку --------------------------------------------
    "Старт: шукаємо «{p}» у тексті": "Start: searching for «{p}» in the text",
    "Порівняння на i = {i}, j = {j}": "Comparison at i = {i}, j = {j}",
    "Розбіжність на i = {i}, j = {j}: стрибок шаблону":
        "Mismatch at i = {i}, j = {j}: pattern jump",
    "Розбіжність на i = {i}, j = 0: зсуваємо i":
        "Mismatch at i = {i}, j = 0: advance i",
    "Повний збіг: шаблон знайдено на позиції {p}":
        "Full match: pattern found at position {p}",
    "Шаблон не знайдено": "Pattern not found",
    "Готово: знайдено на позиції {i}": "Done: found at position {i}",
    "Готово: шаблон відсутній (-1)": "Done: pattern absent (-1)",
    "text[{i}] = «{tc}» = pattern[{j}] → збіг, далі i+1, j+1":
        "text[{i}] = «{tc}» = pattern[{j}] → match, then i+1, j+1",
    "text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}] → j = lps[{j1}] = {nj} (i на місці)":
        "text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}] → j = lps[{j1}] = {nj} (i stays)",
    "text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}], j = 0 → i+1":
        "text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}], j = 0 → i+1",
    "усі {M} символів шаблону збіглися → повертаємо {i}":
        "all {M} pattern chars matched → return {i}",
    "жодне вирівнювання не підійшло → повертаємо -1":
        "no alignment matched → return -1",
    "шаблон стрибає вперед на {d} (j: {j0}→{j1}); i не змінюється":
        "pattern jumps forward by {d} (j: {j0}→{j1}); i unchanged",
    "вже звірений префікс завдовжки {j} лягає на свій суфікс":
        "the already-matched prefix of length {j} lands on its own suffix",

    # --- visualization: лічильники ---------------------------------------------
    "порівнянь: {c}  ·  i не відкочується ✓": "comparisons: {c}  ·  i never rolls back ✓",
    "порівнянь (lps): {c}": "comparisons (lps): {c}",

    # --- visualization: еволюція пошуку (драбинка зі стрибками) ----------------
    "Пошук KMP: вирівнювання зі стрибками за lps":
        "KMP search: alignments jumping by lps",
    "зміщення {o}": "offset {o}",
    "збіг!": "match!",
    "{k} порівн.": "{k} cmp",
    "стрибок +{d}": "jump +{d}",
    "усього порівнянь: {c}  ·  i ніколи не відкочується":
        "total comparisons: {c}  ·  i never rolls back",

    # --- visualization: KMP проти наївного -------------------------------------
    "Наївний: зсув на 1, перечитування": "Naive: shift by 1, re-reading",
    "KMP: стрибок за lps, i ніколи назад": "KMP: jump by lps, i never back",
    "Наївний проти KMP на «{t}» / «{p}»": "Naive vs KMP on «{t}» / «{p}»",
    "наївний: {c} порівнянь": "naive: {c} comparisons",
    "KMP: {c} порівнянь (lps {l} + пошук {s})": "KMP: {c} comparisons (lps {l} + search {s})",

    # --- visualization: монотонність i -----------------------------------------
    "Індекс тексту: KMP не відкочується, наївний — «пилка»":
        "Text index: KMP never rolls back, naive saws",
    "номер порівняння": "comparison number",
    "прочитаний індекс тексту": "text index read",
    "KMP: i лише зростає": "KMP: i only grows",
    "наївний: i+j «відкочується»": "naive: i+j rolls back",

    # --- visualization: складність ---------------------------------------------
    "Скільки порівнянь? KMP O(n+m) проти наївного O(n·m)/O(n²)":
        "How many comparisons? KMP O(n+m) vs naive O(n·m)/O(n²)",
    "довжина тексту n": "text length n",
    "кількість порівнянь (приблизно)": "number of comparisons (approx.)",
    "наївний — найгірший ≈ n² (m ≈ n)": "naive — worst ≈ n² (m ≈ n)",
    "наївний — типовий ≈ n·m": "naive — typical ≈ n·m",
    "KMP ≈ n + m (лінійний)": "KMP ≈ n + m (linear)",

    # --- visualization: інтуїція -----------------------------------------------
    "Ідея KMP: не перечитувати вже звірений префікс":
        "KMP idea: don't re-read the already-matched prefix",
    "наївний почав би з нуля; KMP пам'ятає префікс і стрибає за lps":
        "the naive method would restart from zero; KMP remembers the prefix and jumps by lps",

    # --- visualization: таблиці кроків / підсумки у консоль ---------------------
    "вердикт": "verdict",
    "збіг (i+1, j+1)": "match (i+1, j+1)",
    "стрибок j=lps[j-1]": "jump j=lps[j-1]",
    "зсув i (j=0)": "advance i (j=0)",
    "Текст:   {s}": "Text:    {s}",
    "Шаблон:  {p}": "Pattern: {p}",
    "Таблиця lps: {lps}": "lps table: {lps}",
    "Результат: знайдено на позиції {r}   ·   порівнянь: {c}":
        "Result: found at position {r}   ·   comparisons: {c}",
    "Результат: шаблон не знайдено (-1)   ·   порівнянь: {c}":
        "Result: pattern not found (-1)   ·   comparisons: {c}",

    # --- walkthrough: легенда підсвічування коду -------------------------------
    "активний рядок": "active line",
    "збіг / знайдено": "match / found",
    "розбіжність / відкіт": "mismatch / fallback",
    "просування індексу": "index advance",

    # --- walkthrough: заголовки/підписи знімків (lps) --------------------------
    "Старт побудови lps": "Start building lps",
    "i = {i}, length = {L}: порівнюємо pattern[{i}] і pattern[{L}]":
        "i = {i}, length = {L}: compare pattern[{i}] and pattern[{L}]",
    "збіг → length = {L}, lps[{i}] = {L}": "match → length = {L}, lps[{i}] = {L}",
    "розбіжність, length ≠ 0 → length = lps[{L1}] = {nl}":
        "mismatch, length ≠ 0 → length = lps[{L1}] = {nl}",
    "розбіжність, length = 0 → lps[{i}] = 0": "mismatch, length = 0 → lps[{i}] = 0",
    "Готово": "Done",
    "таблицю lps побудовано за {c} порівнянь": "the lps table is built in {c} comparisons",

    # --- walkthrough: заголовки/підписи знімків (пошук) ------------------------
    "Старт пошуку": "Start searching",
    "i = {i}, j = {j}: порівнюємо main_string[{i}] і pattern[{j}]":
        "i = {i}, j = {j}: compare main_string[{i}] and pattern[{j}]",
    "збіг → i = {i}, j = {j}": "match → i = {i}, j = {j}",
    "розбіжність, j ≠ 0 → j = lps[{j1}] = {nj} (стрибок +{d})":
        "mismatch, j ≠ 0 → j = lps[{j1}] = {nj} (jump +{d})",
    "розбіжність, j = 0 → i = {i}": "mismatch, j = 0 → i = {i}",
    "знайдено на позиції {p}": "found at position {p}",
    "не знайдено → -1": "not found → -1",

    # --- _common.print_saved_location ------------------------------------------
    "\nРисунки збережено у: {path}": "\nFigures saved to: {path}",

    # --- examples/00_intuition -------------------------------------------------
    "Збережено рисунки інтуїції: ідея lps та один стрибок пошуку.":
        "Saved the intuition figures: the lps idea and one search jump.",

    # --- examples/01_lps -------------------------------------------------------
    "Префіксна функція (таблиця lps)": "The prefix function (lps table)",
    "Таблиця lps для «{p}»": "lps table for «{p}»",
    "Шаблон «{p}»: lps = {lps}": "Pattern «{p}»: lps = {lps}",
    "Покрокова побудова таблиці lps для «{p}»":
        "Step-by-step construction of the lps table for «{p}»",
    "  i={i}: {note}": "  i={i}: {note}",
    "збіг «{c}» → length={L}, lps[{i}]={L}": "match «{c}» → length={L}, lps[{i}]={L}",
    "розбіжність, відкіт length = lps[{L1}] = {nl}":
        "mismatch, fall back length = lps[{L1}] = {nl}",
    "розбіжність при length=0 → lps[{i}]=0": "mismatch with length=0 → lps[{i}]=0",
    "Звірка: compute_lps збігається з незалежною брутфорс-перевіркою префікс=суфікс ✓":
        "Cross-check: compute_lps matches the independent brute-force prefix=suffix check ✓",

    # --- examples/02_search ----------------------------------------------------
    "Приклад із конспекту: пошук «{p}»": "Konspekt example: searching for «{p}»",
    "Таблиця lps шаблону «{p}»: {lps}": "lps table of pattern «{p}»: {lps}",
    "Трасування пошуку (одне порівняння на рядок):":
        "Search trace (one comparison per row):",
    "print(kmp_search(raw, pattern)) виводить: {r}":
        "print(kmp_search(raw, pattern)) prints: {r}",
    "Збіг на позиції {r}: символи з {r} починають «{p}».":
        "Match at position {r}: the characters from {r} start «{p}».",
    "Звірка: kmp_search == str.find() == {r} ✓": "Cross-check: kmp_search == str.find() == {r} ✓",

    # --- examples/03_vs_naive --------------------------------------------------
    "KMP проти наївного методу": "KMP vs the naive method",
    "Вхід: текст «{t}», шаблон «{p}»": "Input: text «{t}», pattern «{p}»",
    "  наївний: {c} порівнянь": "  naive: {c} comparisons",
    "  KMP: {c} порівнянь (lps {l} + пошук {s})": "  KMP: {c} comparisons (lps {l} + search {s})",
    "  пошук KMP читає менше символів тексту: {s} проти {n} (а перечитувань — 0)":
        "  KMP's search reads fewer text characters: {s} vs {n} (and 0 re-reads)",
    "Масштабування патологічного випадку (текст «AAAA…», шаблон «AAA…B», m ≈ n/2):":
        "Scaling of the pathological case (text «AAAA…», pattern «AAA…B», m ≈ n/2):",
    "  n={n}: наївний {nv} порівнянь, KMP {k} — наївний у {x} раза(ів) більше":
        "  n={n}: naive {nv} comparisons, KMP {k} — naive does {x}× more",
    "Найгірший для наївного «{t}» / «{p}»: наївний {n}, KMP {k} порівнянь":
        "Naive's worst case «{t}» / «{p}»: naive {n}, KMP {k} comparisons",
    "i у KMP жодного разу не відкотився ✓ (на відміну від наївного)":
        "i in KMP never rolled back ✓ (unlike the naive method)",

    # --- examples/04_animations ------------------------------------------------
    "Генерую GIF/MP4-анімації…": "Generating GIF/MP4 animations…",
    "  {name}: {n} кадрів": "  {name}: {n} frames",

    # --- examples/05_code_walkthrough ------------------------------------------
    "Генерую покрокові панелі «код ↔ дані»…": "Generating step-by-step code ↔ data panels…",
    "Побудова lps «{p}»: код ↔ таблиця": "Building lps for «{p}»: code ↔ table",
    "Пошук «{p}»: код ↔ вирівнювання": "Searching for «{p}»: code ↔ alignment",
    "  {name}: сітка, {n} рядків": "  {name}: grid, {n} rows",
    "  {name}: анімація, {n} кадрів": "  {name}: animation, {n} frames",

    # --- animation.save_animation (діагностика MP4, рідкісні шляхи) ------------
    "  ({name} пропущено — ffmpeg недоступний; pip install imageio-ffmpeg для відео)":
        "  ({name} skipped — ffmpeg unavailable; pip install imageio-ffmpeg for video)",
    "  ({name} пропущено: {err})": "  ({name} skipped: {err})",
}
