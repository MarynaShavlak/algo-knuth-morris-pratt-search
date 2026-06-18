"""Реалізації алгоритму Кнута-Морріса-Пратта (KMP) для пошуку в рядках.

Задача рядкового пошуку та сама, що й у [наївному методі](https://github.com/MarynaShavlak/algo-naive-string-search):
знайти, з якої позиції **шаблон** (``pattern``, підрядок) входить у **головний
рядок** (``main_string``, текст). Наївний метод після розбіжності зсувається на
**одну** позицію й ПОВТОРНО звіряє вже порівняні символи (індекс тексту при цьому
може «відкочуватися»). KMP цього не робить: він спершу **один раз** аналізує сам
шаблон і будує **префіксну функцію** — таблицю ``lps`` (*longest prefix suffix*),
яка на кожній розбіжності підказує, на скільки «відкотити» індекс шаблону ``j``,
не торкаючись тексту. Завдяки цьому індекс тексту ``i`` **ніколи не зменшується**,
а сумарна робота лінійна — :math:`O(n + m)`.

Алгоритм складається з **двох фаз**:

1. **Передобробка** — :func:`compute_lps` будує таблицю ``lps`` із самого шаблону
   за :math:`O(m)`, не дивлячись на текст.
2. **Пошук** — :func:`kmp_search` робить **один прохід** тексту за :math:`O(n)`,
   використовуючи ``lps`` для розумних стрибків шаблону.

Модуль містить кілька рівнів реалізації — від базової «з конспекту» до
навчально-інструментованої:

* :func:`compute_lps` — побудова таблиці ``lps`` (код з конспекту). Серце KMP.
* :func:`kmp_search` — базова реалізація пошуку з конспекту: повертає **позицію**
  першого входження шаблону (або ``-1``). Саме її код розібрано в README рядок за
  рядком.
* :func:`kmp_search_all` — **усі** позиції входжень (а не лише перша): базовий
  пошук виходить на першому збігу й мовчить про решту.
* :func:`compute_lps_steps` / :func:`kmp_search_steps` — інструментовані версії
  для покрокового розбору. Повторюють логіку базових реалізацій **дія в дію**,
  але дорогою кладуть у **журнал подій** знімок стану разом із лічильниками. Саме
  їх використовують візуалізації.

Допоміжні утиліти: :func:`count_lps_comparisons`, :func:`count_search_comparisons`,
:func:`count_kmp_comparisons` (порівняння символів без журналу) і
:func:`count_naive_comparisons` (лічильник наївного методу — для контрастного
графіка «KMP проти наївного»), а також :func:`kmp_read_positions` /
:func:`naive_read_positions` (послідовності індексів тексту — для діаграми
монотонності ``i``).

Цей модуль НЕ залежить від ``matplotlib`` — ``import knuth_morris_pratt_search``
лишається легким.
"""

from __future__ import annotations

from typing import Dict, List

#: Один запис журналу подій (:func:`compute_lps_steps` / :func:`kmp_search_steps`).
Event = Dict[str, object]


# ===========================================================================
# Фаза 1 — ПЕРЕДОБРОБКА: префіксна функція (таблиця lps)
# ===========================================================================
def compute_lps(pattern):
    """Побудувати таблицю ``lps`` (префіксну функцію) шаблону — код з конспекту.

    ``lps[i]`` — довжина найбільшого **власного** префікса відрізка
    ``pattern[0..i]``, який одночасно є його суфіксом (і не дорівнює всьому
    відрізку). Таблиця вказує, на скільки «відкотити» індекс шаблону ``j`` у разі
    розбіжності під час пошуку, щоб не повертатися до початку шаблону й не
    перечитувати текст.

    Логіка (з конспекту): ведемо ``length`` — довжину поточного збіжного
    префікса-суфікса — та ітеруємо ``i`` від ``1``. Якщо ``pattern[i]``
    збігається з ``pattern[length]`` — префікс подовжується (``length += 1``,
    ``lps[i] = length``). Якщо ні й ``length != 0`` — «відкочуємо» ``length`` на
    ``lps[length - 1]`` і перевіряємо знову, **не просуваючи ``i``** (саме це
    уникає зайвих перевірок). Якщо ``length == 0`` — префікса немає,
    ``lps[i] = 0`` і йдемо далі.

    Складність: :math:`O(m)`, де ``m = len(pattern)``; пам'ять — :math:`O(m)` під
    саму таблицю. Текст тут не використовується взагалі.
    """
    lps = [0] * len(pattern)
    length = 0
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


# ===========================================================================
# Фаза 2 — ПОШУК: один прохід тексту з використанням lps
# ===========================================================================
def kmp_search(main_string, pattern):
    """Базова реалізація пошуку KMP (код з конспекту).

    Код навмисно збережено у вигляді «з конспекту» — саме він розібраний у README
    рядок за рядком. Спершу будує таблицю ``lps`` (:func:`compute_lps`), тоді
    робить **один прохід** тексту: порівнює ``pattern[j]`` із ``main_string[i]``;
    на збігу просуває обидва індекси (``i += 1``, ``j += 1``); на розбіжності, якщо
    ``j != 0``, **відкочує лише шаблон** (``j = lps[j - 1]``), а індекс тексту
    ``i`` лишає на місці; якщо ``j == 0`` — просуває ``i``. Щойно ``j == M`` — усі
    символи шаблону збіглися, повертає позицію початку входження ``i - j``. Якщо
    прохід завершився — повертає ``-1``.

    Визначальна риса (на відміну від наївного методу): індекс тексту ``i``
    **ніколи не зменшується**, тож жоден символ тексту не перечитується.

    Складність: :math:`O(n + m)` посимвольних порівнянь (де
    ``n = len(main_string)``, ``m = len(pattern)``) — лінійна.

    .. note::
       Це **дослівний** код конспекту. На **порожньому шаблоні** (``M == 0``)
       вираз ``pattern[j]`` (тобто ``pattern[0]``) одразу дасть ``IndexError`` —
       цю межу окремо розібрано в README. Безпечну обробку порожнього шаблону
       дають :func:`kmp_search_all` та :func:`kmp_search_steps`.
    """
    M = len(pattern)
    N = len(main_string)
    lps = compute_lps(pattern)
    i = j = 0
    while i < N:
        if pattern[j] == main_string[i]:
            i += 1
            j += 1
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1
        if j == M:
            return i - j
    return -1  # якщо підрядок не знайдено


def kmp_search_all(main_string, pattern):
    """Усі позиції входжень ``pattern`` у ``main_string`` (а не лише перша).

    Базовий :func:`kmp_search` зупиняється на **першому** збігу. Якщо потрібні
    **всі** входження (зокрема такі, що перекриваються, як-от ``"AB"`` у
    ``"ABABAB"`` → ``[0, 2, 4]``), після кожного знайденого збігу (``j == M``)
    фіксуємо позицію ``i - j`` і продовжуємо, відкотивши ``j = lps[j - 1]`` —
    рівно той самий стрибок, що й на звичайній розбіжності.

    Повертає список позицій (порожній, якщо входжень немає). Для **порожнього
    шаблону** безпечно повертає ``[0, 1, …, N]`` (порожній рядок «міститься» на
    кожній позиції), не індексуючи шаблон.
    """
    M = len(pattern)
    N = len(main_string)
    if M == 0:
        return list(range(N + 1))

    lps = compute_lps(pattern)
    positions: List[int] = []
    i = j = 0
    while i < N:
        if pattern[j] == main_string[i]:
            i += 1
            j += 1
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1
        if j == M:
            positions.append(i - j)   # збіг: фіксуємо й продовжуємо (не виходимо)
            j = lps[j - 1]
    return positions


# ===========================================================================
# Інструментовані версії (журнал подій для покрокового розбору)
# ===========================================================================
def compute_lps_steps(pattern) -> "tuple[List[int], List[Event]]":
    """Інструментована побудова ``lps`` для покрокового розбору.

    Повторює :func:`compute_lps` **дія в дію** — той самий порядок порівнянь і
    «відкотів» ``length`` — але дорогою кладе у журнал знімки стану. Шаблон не
    змінюється, рухаються лише індекси ``i`` (поточна позиція) та ``length``
    (довжина збіжного префікса-суфікса).

    :returns: кортеж ``(lps, events)``, де ``lps`` — готова таблиця, а ``events``
        — журнал подій. Типи подій (поле ``kind``):

        * ``"init"`` — стартовий знімок (шаблон, ``M``); ``lps[0] = 0`` уже задано;
        * ``"compare"`` — порівняли ``pattern[i]`` із ``pattern[length]``
          (``match`` — ``True``/``False``); кожна така подія збільшує
          ``comparisons`` рівно на одиницю;
        * ``"set"`` — символи збіглися: ``length += 1``, ``lps[i] = length``
          (префікс подовжився);
        * ``"fallback"`` — розбіжність за ``length != 0``: ``length = lps[length-1]``
          (відкочуємо ``length``, **не просуваючи ``i``**); ``new_length`` — нове
          значення;
        * ``"zero"`` — розбіжність за ``length == 0``: ``lps[i] = 0``;
        * ``"advance"`` — просування ``i += 1`` (після ``set`` або ``zero``);
        * ``"final"`` — підсумок (готова таблиця ``lps``).

        Спільні поля будь-якої події: ``phase`` (``"lps"``), ``pattern`` / ``M``,
        ``lps`` (знімок таблиці на цей момент), ``i`` (поточна позиція або ``None``),
        ``length`` (довжина збіжного префікса-суфікса), ``char_i`` /``char_len``
        (символи ``pattern[i]`` / ``pattern[length]`` для порівнянь), ``match``,
        ``new_length`` (для ``fallback``) та ``comparisons``.
    """
    M = len(pattern)
    lps = [0] * M
    length = 0
    comparisons = 0

    def snapshot(kind: str, *, i=None, char_i=None, char_len=None, match=None,
                 new_length=None) -> Event:
        return {
            "kind": kind,
            "phase": "lps",
            "pattern": pattern,
            "M": M,
            "lps": list(lps),
            "i": i,
            "length": length,
            "char_i": char_i,
            "char_len": char_len,
            "match": match,
            "new_length": new_length,
            "comparisons": comparisons,
        }

    events: List[Event] = [snapshot("init", i=1)]

    i = 1
    while i < M:
        ci, cl = pattern[i], pattern[length]
        comparisons += 1
        is_match = ci == cl
        events.append(snapshot("compare", i=i, char_i=ci, char_len=cl, match=is_match))
        if is_match:
            length += 1
            lps[i] = length
            events.append(snapshot("set", i=i, char_i=ci, char_len=cl, match=True))
            i += 1
            events.append(snapshot("advance", i=i))
        else:
            if length != 0:
                new_len = lps[length - 1]
                events.append(snapshot("fallback", i=i, char_i=ci, char_len=cl,
                                       match=False, new_length=new_len))
                length = new_len
            else:
                lps[i] = 0
                events.append(snapshot("zero", i=i, char_i=ci, char_len=cl, match=False))
                i += 1
                events.append(snapshot("advance", i=i))

    events.append(snapshot("final", i=i))
    return lps, events


def kmp_search_steps(main_string, pattern) -> "tuple[int, List[Event]]":
    """Інструментований пошук KMP для покрокового розбору.

    Повторює :func:`kmp_search` **дія в дію** — той самий порядок порівнянь,
    стрибків ``j = lps[j-1]`` і просувань ``i`` — але дорогою кладе у журнал
    знімки стану. Текст і шаблон **не змінюються**, рухаються лише індекси ``i``
    (позиція в тексті) та ``j`` (позиція в шаблоні). Ключовий інваріант,
    зафіксований у журналі: значення ``i`` **ніколи не зменшується**.

    :returns: кортеж ``(result, events)``, де ``result`` — позиція першого
        входження або ``-1``, а ``events`` — журнал подій. Типи подій
        (поле ``kind``):

        * ``"init"`` — стартовий знімок (текст, шаблон, ``lps``, ``N``, ``M``);
        * ``"compare"`` — порівняли ``pattern[j]`` із ``main_string[i]``
          (``match`` — ``True``/``False``); кожна така подія збільшує
          ``comparisons`` рівно на одиницю;
        * ``"advance_both"`` — символи збіглися: ``i += 1``, ``j += 1``;
        * ``"shift"`` — розбіжність за ``j != 0``: ``j = lps[j-1]`` (шаблон
          стрибає вперед, **індекс тексту ``i`` фіксований**); ``jump`` — на
          скільки позицій стрибнув шаблон (``j_старе - lps[j_старе-1]``);
        * ``"advance_i"`` — розбіжність за ``j == 0``: ``i += 1`` (шаблон з нуля);
        * ``"match_found"`` — ``j == M``: усі символи шаблону збіглися,
          повертаємо позицію ``i - j``;
        * ``"not_found"`` — прохід завершився без збігу, результат ``-1``;
        * ``"final"`` — підсумок (``result`` і лічильники).

        Спільні поля будь-якої події: ``phase`` (``"search"``), ``text`` /
        ``pattern`` (незмінні рядки), ``lps`` (таблиця префіксної функції),
        ``N`` / ``M`` (довжини), ``i`` (позиція в тексті), ``j`` (позиція в
        шаблоні), ``offset`` (зміщення шаблону вздовж тексту, ``i - j``),
        ``text_char`` / ``pattern_char`` (символи для порівнянь), ``match``,
        ``jump`` (величина стрибка шаблону для ``shift``), ``comparisons``,
        ``i_monotonic`` (``True``, доки ``i`` жодного разу не зменшилося) та
        ``result``.

        **Порожній шаблон** (``M == 0``) обробляється безпечно: збіг на позиції
        ``0`` без індексування шаблону (на відміну від дослівного
        :func:`kmp_search`, що дав би ``IndexError``).
    """
    M = len(pattern)
    N = len(main_string)
    lps = compute_lps(pattern) if M else []

    comparisons = 0
    i = j = 0
    prev_i = 0
    i_monotonic = True

    def snapshot(kind: str, *, text_char=None, pattern_char=None, match=None,
                 jump=None, result=None) -> Event:
        return {
            "kind": kind,
            "phase": "search",
            "text": main_string,
            "pattern": pattern,
            "lps": list(lps),
            "N": N,
            "M": M,
            "i": i,
            "j": j,
            "offset": i - j,
            "text_char": text_char,
            "pattern_char": pattern_char,
            "match": match,
            "jump": jump,
            "comparisons": comparisons,
            "i_monotonic": i_monotonic,
            "result": result,
        }

    events: List[Event] = [snapshot("init")]

    # Порожній шаблон: безпечна обробка (дослівний kmp_search дав би IndexError).
    if M == 0:
        events.append(snapshot("match_found", result=0))
        events.append(snapshot("final", result=0))
        return 0, events

    result = -1
    while i < N:
        tc = main_string[i]
        pc = pattern[j]
        comparisons += 1
        is_match = pc == tc
        events.append(snapshot("compare", text_char=tc, pattern_char=pc, match=is_match))
        if is_match:
            i += 1
            j += 1
            if i < prev_i:
                i_monotonic = False
            prev_i = i
            events.append(snapshot("advance_both"))
        elif j != 0:
            jump = j - lps[j - 1]   # на скільки шаблон стрибає вперед
            j = lps[j - 1]
            events.append(snapshot("shift", jump=jump))
        else:
            i += 1
            if i < prev_i:
                i_monotonic = False
            prev_i = i
            events.append(snapshot("advance_i"))
        if j == M:
            result = i - j
            events.append(snapshot("match_found", result=result))
            break

    if result < 0:
        events.append(snapshot("not_found", result=-1))
    events.append(snapshot("final", result=result))
    return result, events


# ===========================================================================
# Лічильники (без журналу) — для таблиць «ціни» та контрастних графіків
# ===========================================================================
def count_lps_comparisons(pattern) -> int:
    """Кількість порівнянь символів шаблону під час побудови ``lps``.

    Рахує через :func:`compute_lps_steps`, тож число гарантовано збігається з
    показаним у покрокових кадрах. Лінійне за ``m`` (амортизовано :math:`O(m)`).
    """
    _, events = compute_lps_steps(pattern)
    return int(events[-1]["comparisons"])


def count_search_comparisons(main_string, pattern) -> int:
    """Кількість посимвольних порівнянь ``pattern[j] == main_string[i]`` у пошуку.

    Рахує через :func:`kmp_search_steps`. Амортизовано :math:`O(n)` (індекс ``i``
    ніколи не відкочується).
    """
    _, events = kmp_search_steps(main_string, pattern)
    return int(events[-1]["comparisons"])


def count_kmp_comparisons(main_string, pattern) -> Dict[str, int]:
    """Сумарна «ціна» KMP у порівняннях: передобробка + пошук.

    :returns: словник ``{"lps": …, "search": …, "total": …}``, де ``total`` —
        сума порівнянь обох фаз. Це і є :math:`O(n + m)`, що його README
        протиставляє наївному :math:`O(n \\cdot m)`.
    """
    lps_c = count_lps_comparisons(pattern)
    search_c = count_search_comparisons(main_string, pattern)
    return {"lps": lps_c, "search": search_c, "total": lps_c + search_c}


def count_naive_comparisons(main_string, pattern) -> int:
    """Кількість посимвольних порівнянь **наївного** методу на тому самому вході.

    Легка копія лічильника наївного пошуку (``main_string[i+j] == pattern[j]``):
    для кожного зміщення ``i`` звіряємо символи зліва направо, доки збігаються;
    на розбіжності зсуваємо шаблон на 1. Потрібна лише для **контрастного
    графіка** «KMP проти наївного» та звірки лічильників — серце KMP вона не
    реалізує. У найгіршому випадку (``"AAAA…"`` / ``"AAA…B"``) дає
    :math:`\\approx (N-M+1)\\cdot M`, тоді як KMP лишається лінійним.
    """
    M = len(pattern)
    N = len(main_string)
    if M == 0:
        return 0
    comparisons = 0
    for i in range(N - M + 1):
        j = 0
        while j < M:
            comparisons += 1
            if main_string[i + j] != pattern[j]:
                break
            j += 1
    return comparisons


# ===========================================================================
# Послідовності прочитаних індексів тексту — для діаграми монотонності i
# ===========================================================================
def kmp_read_positions(main_string, pattern) -> List[int]:
    """Індекс тексту ``i``, прочитаний на КОЖНОМУ порівнянні символів у KMP.

    Послідовність **не спадає** (``i`` ніколи не відкочується) — це й показує
    діаграма монотонності. Береться з подій ``compare`` журналу
    :func:`kmp_search_steps`.
    """
    _, events = kmp_search_steps(main_string, pattern)
    return [int(e["i"]) for e in events if e["kind"] == "compare"]


def naive_read_positions(main_string, pattern) -> List[int]:
    """Індекс тексту (``i + j``), прочитаний на КОЖНОМУ порівнянні наївного методу.

    На противагу :func:`kmp_read_positions`, ця послідовність **«пилкоподібна»**:
    після кожної розбіжності зміщення зсувається на 1, а позиція звірки
    «відкочується» назад (наївний перечитує вже звірені символи). Саме цей контраст
    ілюструє перевагу KMP.
    """
    M = len(pattern)
    N = len(main_string)
    positions: List[int] = []
    if M == 0:
        return positions
    for i in range(N - M + 1):
        j = 0
        while j < M:
            positions.append(i + j)
            if main_string[i + j] != pattern[j]:
                break
            j += 1
    return positions
